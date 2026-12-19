import httpx
import pytest
from dex_client import (
    TokenMarketStats,
    fetch_token_stats,
    format_stats_message,
    format_usd,
    select_best_pair,
)

def test_select_best_pair_picks_highest_liquidity():
    pairs = [
        {"pairAddress": "0x1", "liquidity": {"usd": 12000}},
        {"pairAddress": "0x2", "liquidity": {"usd": 485000}},
        {"pairAddress": "0x3", "liquidity": {"usd": 95000}},
    ]
    best = select_best_pair(pairs)
    assert best is not None
    assert best["pairAddress"] == "0x2"

def test_format_usd_scales_numbers():
    assert format_usd(2_500_000) == "$2.50M"
    assert format_usd(45_200) == "$45,200"
    assert format_usd(12.345) == "$12.35"
    assert format_usd(0.000412) == "$0.000412"

@pytest.mark.asyncio
async def test_fetch_token_stats_parses_response():
    mock_payload = {
        "pairs": [
            {
                "chainId": "base",
                "dexId": "uniswap",
                "pairAddress": "0xabc",
                "url": "https://dexscreener.com",
                "baseToken": {"name": "Demo Token", "symbol": "DEMO"},
                "priceUsd": "1.25",
                "priceChange": {"h24": 14.5},
                "liquidity": {"usd": 250000},
                "volume": {"h24": 88000},
                "fdv": 1250000,
            }
        ]
    }

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=mock_payload)

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        stats = await fetch_token_stats("0x123", client=client)

    assert isinstance(stats, TokenMarketStats)
    assert stats.symbol == "DEMO"
    assert stats.chain_id == "BASE"
    assert stats.liquidity_usd == 250000.0

    msg = format_stats_message(stats, mode="full")
    assert "Demo Token ($DEMO)" in msg
    assert "+14.50%" in msg
