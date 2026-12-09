from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .config import settings
from .market import get_binance_snapshot, binance_exchange, analyze_price_action
from .news import fetch_news, assess_news
from .decision import make_decision
from .execution import get_executor, ExecutionBlocked

app = FastAPI(title="Arena Legends Trading API", version="0.1.0")

class AnalyzeRequest(BaseModel):
    symbol: str = Field(default="BTC/USDT", pattern=r"^[A-Z0-9]+/[A-Z0-9]+$")
    timeframe: str = "1m"
    limit: int = Field(default=40, ge=8, le=200)

@app.get("/health")
def health():
    return {"status": "ok", "mode": settings.arena_mode, "live_allowed": settings.live_allowed,
            "execution": "PAPER_ONLY"}

@app.get("/news")
def news():
    items = fetch_news()
    return {"items": items, "assessment": assess_news(items)}

@app.post("/analyze")
def analyze(req: AnalyzeRequest):
    try:
        ex = binance_exchange(settings.binance_api_key, settings.binance_api_secret, settings.binance_testnet)
        snapshot = get_binance_snapshot(req.symbol, settings.binance_api_key, settings.binance_api_secret, settings.binance_testnet).as_dict()
        candles = ex.fetch_ohlcv(req.symbol, timeframe=req.timeframe, limit=req.limit)
        price_action = analyze_price_action(candles)
        news_report = assess_news(fetch_news())
        decision = make_decision(price_action, snapshot, news_report)
        return {"snapshot": snapshot, "price_action": price_action, "news": news_report, "decision": decision.as_dict()}
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Data provider unavailable: {type(exc).__name__}: {exc}")

@app.post("/paper-order")
def paper_order(venue: str, symbol: str, side: str, quantity: float, stop: float, target: float):
    try:
        return get_executor().submit(venue, symbol, side.upper(), quantity, stop, target)
    except (ExecutionBlocked, ValueError) as exc:
        raise HTTPException(status_code=403, detail=str(exc))
