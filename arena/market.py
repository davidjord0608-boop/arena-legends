from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any
import math
import ccxt

@dataclass
class MarketSnapshot:
    exchange: str
    symbol: str
    last: float
    bid: float
    ask: float
    spread_pct: float
    change_pct: float
    quote_volume: float
    orderbook_imbalance: float | None
    sample_count: int

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

def binance_exchange(api_key: str = "", secret: str = "", testnet: bool = True):
    ex = ccxt.binance({"apiKey": api_key, "secret": secret, "enableRateLimit": True})
    if testnet:
        ex.set_sandbox_mode(True)
    return ex

def get_binance_snapshot(symbol: str, api_key: str = "", secret: str = "", testnet: bool = True) -> MarketSnapshot:
    ex = binance_exchange(api_key, secret, testnet)
    ticker = ex.fetch_ticker(symbol)
    book = ex.fetch_order_book(symbol, limit=20)
    last, bid, ask = (float(ticker.get(k) or 0) for k in ("last", "bid", "ask"))
    spread = ((ask - bid) / last * 100) if last else 0.0
    bids = sum(float(x[1]) for x in book.get("bids", [])[:10])
    asks = sum(float(x[1]) for x in book.get("asks", [])[:10])
    total = bids + asks
    imbalance = ((bids - asks) / total) if total else None
    return MarketSnapshot("binance", symbol, last, bid, ask, spread,
        float(ticker.get("percentage") or 0), float(ticker.get("quoteVolume") or 0),
        imbalance, len(book.get("bids", [])) + len(book.get("asks", [])))

def analyze_price_action(ohlcv: list[list[float]]) -> dict[str, float | str]:
    """Describe raw returns/range/volume; intentionally no classic indicators."""
    if len(ohlcv) < 8:
        return {"bias": "NEUTRAL", "confidence": 0.0, "reason": "Not enough candles"}
    closes = [float(c[4]) for c in ohlcv if c[4]]
    highs = [float(c[2]) for c in ohlcv if c[2]]
    lows = [float(c[3]) for c in ohlcv if c[3]]
    volumes = [float(c[5]) for c in ohlcv]
    if len(closes) < 8 or closes[-8] <= 0:
        return {"bias": "NEUTRAL", "confidence": 0.0, "reason": "Invalid candle data"}
    move = (closes[-1] / closes[-8] - 1) * 100
    recent_high, recent_low = max(highs[-5:]), min(lows[-5:])
    range_pct = (recent_high - recent_low) / closes[-1] * 100 if closes[-1] else 0
    avg_vol = sum(volumes[-7:-1]) / max(1, len(volumes[-7:-1]))
    vol_ratio = volumes[-1] / avg_vol if avg_vol > 0 else 1.0
    bias = "BULLISH" if move > 0.15 else "BEARISH" if move < -0.15 else "NEUTRAL"
    confidence = min(0.85, abs(move) / 1.2 * 0.55 + min(vol_ratio, 2) / 2 * 0.2 + min(range_pct, 1) * 0.1)
    return {"bias": bias, "confidence": round(confidence, 3), "move_pct": round(move, 4),
            "recent_range_pct": round(range_pct, 4), "volume_ratio": round(vol_ratio, 3)}
