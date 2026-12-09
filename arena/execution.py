from __future__ import annotations
from .config import settings

class ExecutionBlocked(RuntimeError):
    pass

class PaperExecutor:
    def submit(self, venue: str, symbol: str, side: str, quantity: float, stop: float, target: float):
        if side not in ("BUY", "SELL") or quantity <= 0:
            raise ValueError("Invalid paper order")
        return {"status": "PAPER_ACCEPTED", "venue": venue, "symbol": symbol,
                "side": side, "quantity": quantity, "stop": stop, "target": target}

def get_executor():
    # Live adapters are intentionally not wired in this foundation.
    # The dual live gate prevents accidental real-money execution.
    if settings.live_allowed:
        raise ExecutionBlocked("Live execution adapter not implemented/validated; use paper mode.")
    return PaperExecutor()
