# DEX Token Community Bot (`aiogram 3` + `httpx`)

[![CI](https://github.com)](https://github.com)

Async Telegram bot for crypto token groups and communities. Fetches real-time token price, DEX pool liquidity, 24h volume, and FDV with **zero paid API keys** via public DEXScreener endpoints.

## Features
- **Group & DM Commands:** `/price`, `/liq`, `/stats`, plus on-demand lookup `/stats <contract_address>` for EVM, Base, Arbitrum, BSC, and Solana tokens.
- **Interactive Inline Controls:** One-tap `Refresh` button, direct DEX chart link, swap link, and optional **Telegram Mini App** launcher button.
- **Zero-API-Key Architecture:** Works immediately out of the box without paid RPC or data subscriptions.
- **Production-Ready:** Async `httpx` client, `pytest` unit suite, GitHub Actions CI, and `Dockerfile`.

## Quick Start

```bash
git clone https://github.com/max-dev-w3/dex-token-community-bot.git
cd dex-token-community-bot
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Add your TELEGRAM_BOT_TOKEN to .env
python bot.py
```

## Custom Turnkey Setup for Token Teams
Need a branded version deployed for your token community (custom alerts, whale buy notifications, branded Telegram Mini App dashboard, and hosting setup)?
- **Delivery:** 48 hours (fixed-price setup)
- **Contact:** [@maksbiscuit](https://t.me/maksbiscuit) on Telegram
