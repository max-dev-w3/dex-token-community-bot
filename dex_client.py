from dataclasses import dataclass
from typing import Any, Optional
import httpx

DEXSCREENER_TOKEN_URL = "https://api.dexscreener.com/latest/dex/tokens/{address}"

@dataclass
class TokenMarketStats:
    name: str
    symbol: str
    chain_id: str
    dex_id: str
    pair_address: str
    price_usd: float
    price_change_24h: float
    liquidity_usd: float
    volume_24h_usd: float
    fdv_usd: float
    dexscreener_url: str

def select_best_pair(pairs: list[dict[str, Any]]) -> Optional[dict[str, Any]]:
    if not pairs:
        return None
    return max(
        pairs,
        key=lambda p: float((p.get("liquidity") or {}).get("usd") or 0.0),
    )

async def fetch_token_stats(
    token_address: str,
    client: Optional[httpx.AsyncClient] = None,
) -> Optional[TokenMarketStats]:
    url = DEXSCREENER_TOKEN_URL.format(address=token_address.strip())
    close_client = False
    if client is None:
        client = httpx.AsyncClient(timeout=10.0)
        close_client = True

    try:
        response = await client.get(url)
        response.raise_for_status()
        payload = response.json()
    finally:
        if close_client:
            await client.aclose()

    pairs = payload.get("pairs") or []
    best = select_best_pair(pairs)
    if not best:
        return None

    base_token = best.get("baseToken") or {}
    liquidity = best.get("liquidity") or {}
    volume = best.get("volume") or {}
    price_change = best.get("priceChange") or {}

    return TokenMarketStats(
        name=str(base_token.get("name") or "Unknown Token"),
        symbol=str(base_token.get("symbol") or "TOKEN"),
        chain_id=str(best.get("chainId") or "unknown").upper(),
        dex_id=str(best.get("dexId") or "dex").capitalize(),
        pair_address=str(best.get("pairAddress") or ""),
        price_usd=float(best.get("priceUsd") or 0.0),
        price_change_24h=float(price_change.get("h24") or 0.0),
        liquidity_usd=float(liquidity.get("usd") or 0.0),
        volume_24h_usd=float(volume.get("h24") or 0.0),
        fdv_usd=float(best.get("fdv") or 0.0),
        dexscreener_url=str(best.get("url") or f"https://dexscreener.com{token_address}"),
    )

def format_usd(value: float) -> str:
    if value >= 1_000_000:
        return f"${value / 1_000_000:,.2f}M"
    if value >= 1_000:
        return f"${value:,.0f}"
    if value >= 1:
        return f"${value:,.2f}"
    if value > 0:
        return f"${value:.6f}"
    return "$0.00"

def format_stats_message(stats: TokenMarketStats, mode: str = "full") -> str:
    trend_icon = "🟢" if stats.price_change_24h >= 0 else "🔴"
    sign = "+" if stats.price_change_24h >= 0 else ""

    if mode == "price":
        return (
            f"💰 <b>{stats.name} (${stats.symbol})</b> · <code>{stats.chain_id}</code>\n\n"
            f"• <b>Price:</b> <code>{format_usd(stats.price_usd)}</code> "
            f"({trend_icon} <b>{sign}{stats.price_change_24h:.2f}%</b> 24h)\n"
            f"• <b>24h Volume:</b> <code>{format_usd(stats.volume_24h_usd)}</code>\n"
            f"• <b>DEX:</b> {stats.dex_id}"
        )

    if mode == "liq":
        return (
            f"💧 <b>{stats.name} (${stats.symbol}) Liquidity</b> · <code>{stats.chain_id}</code>\n\n"
            f"• <b>Pool Liquidity:</b> <code>{format_usd(stats.liquidity_usd)}</code>\n"
            f"• <b>24h Volume:</b> <code>{format_usd(stats.volume_24h_usd)}</code>\n"
            f"• <b>FDV:</b> <code>{format_usd(stats.fdv_usd)}</code>\n"
            f"• <b>Top DEX:</b> {stats.dex_id}"
        )

    return (
        f"📊 <b>{stats.name} (${stats.symbol}) — Live DEX Telemetry</b>\n"
        f"Network: <code>{stats.chain_id}</code> | DEX: <b>{stats.dex_id}</b>\n\n"
        f"💵 <b>Price:</b> <code>{format_usd(stats.price_usd)}</code> "
        f"({trend_icon} <b>{sign}{stats.price_change_24h:.2f}%</b>)\n"
        f"💧 <b>Liquidity:</b> <code>{format_usd(stats.liquidity_usd)}</code>\n"
        f"📈 <b>24h Volume:</b> <code>{format_usd(stats.volume_24h_usd)}</code>\n"
        f"🏦 <b>FDV:</b> <code>{format_usd(stats.fdv_usd)}</code>"
    )
