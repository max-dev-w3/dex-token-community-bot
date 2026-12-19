import asyncio
import logging
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
    WebAppInfo,
)

from dex_client import TokenMarketStats, fetch_token_stats, format_stats_message

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
DEFAULT_TOKEN_ADDRESS = os.getenv(
    "DEFAULT_TOKEN_ADDRESS",
    "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
)
BUY_URL = os.getenv("BUY_URL", "https://uniswap.org")
MINI_APP_URL = os.getenv("MINI_APP_URL", "").strip()

dp = Dispatcher()

def build_keyboard(stats: TokenMarketStats, token_address: str) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = [
        [
            InlineKeyboardButton(text="📊 Chart", url=stats.dexscreener_url),
            InlineKeyboardButton(text="💱 Trade on DEX", url=BUY_URL),
        ],
        [
            InlineKeyboardButton(
                text="🔄 Refresh",
                callback_data=f"refresh:{token_address[:44]}",
            )
        ],
    ]
    if MINI_APP_URL.startswith("https://"):
        rows.append(
            [
                InlineKeyboardButton(
                    text="📱 Open Live Mini App",
                    web_app=WebAppInfo(url=MINI_APP_URL),
                )
            ]
        )
    return InlineKeyboardMarkup(inline_keyboard=rows)

def extract_address(message: Message) -> str:
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) > 1 and parts[1].strip():
        return parts[1].strip()
    return DEFAULT_TOKEN_ADDRESS

async def send_token_report(message: Message, mode: str) -> None:
    address = extract_address(message)
    try:
        stats = await fetch_token_stats(address)
    except Exception as exc:
        logging.exception("Failed to fetch DEX stats: %s", exc)
        await message.answer("⚠️ Temporary DEX API timeout. Please try again in a few seconds.")
        return

    if not stats:
        await message.answer(
            "❌ No active DEX liquidity pools found for this contract address.\n"
            "Usage: <code>/price &lt;token_contract_address&gt;</code>"
        )
        return

    text = format_stats_message(stats, mode=mode)
    keyboard = build_keyboard(stats, address)
    await message.answer(text, reply_markup=keyboard, disable_web_page_preview=True)

@dp.message(Command("start", "help"))
async def cmd_start(message: Message) -> None:
    await message.answer(
        "👋 <b>DEX Community Telemetry Bot</b>\n\n"
        "Instant on-chain price, pool liquidity, and 24h volume right inside your Telegram group.\n\n"
        "<b>Commands:</b>\n"
        "• /price — Live token price & 24h change\n"
        "• /liq — Top DEX pool liquidity & FDV\n"
        "• /stats — Full market telemetry card\n"
        "• <code>/stats &lt;contract_address&gt;</code> — Check any EVM / Solana / Base token"
    )

@dp.message(Command("price"))
async def cmd_price(message: Message) -> None:
    await send_token_report(message, mode="price")

@dp.message(Command("liq"))
async def cmd_liq(message: Message) -> None:
    await send_token_report(message, mode="liq")

@dp.message(Command("stats"))
async def cmd_stats(message: Message) -> None:
    await send_token_report(message, mode="full")

@dp.callback_query(F.data.startswith("refresh:"))
async def cb_refresh(callback: CallbackQuery) -> None:
    address = callback.data.split(":", 1)[1] if callback.data else DEFAULT_TOKEN_ADDRESS
    stats = await fetch_token_stats(address)
    if not stats or not callback.message:
        await callback.answer("Unable to refresh right now.", show_alert=False)
        return

    text = format_stats_message(stats, mode="full")
    keyboard = build_keyboard(stats, address)
    try:
        await callback.message.edit_text(
            text,
            reply_markup=keyboard,
            disable_web_page_preview=True,
        )
    except Exception:
        pass
    await callback.answer("Updated ✓")

async def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in your .env file before running bot.py")

    logging.basicConfig(level=logging.INFO)
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
