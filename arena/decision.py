from __future__ import annotations
from dataclasses import dataclass, asdict
from .config import settings

@dataclass
class Decision:
    action: str
    confidence: float
    market_bias: str
    news_status: str
    reasons: list[str]
    risk_pct: float
    allowed_to_execute: bool

    def as_dict(self):
        return asdict(self)

def make_decision(price_action: dict, snapshot: dict, news_report: dict) -> Decision:
    reasons = []
    bias = str(price_action.get("bias", "NEUTRAL"))
    confidence = float(price_action.get("confidence", 0))
    imbalance = snapshot.get("orderbook_imbalance")
    if imbalance is not None:
        if bias == "BULLISH" and imbalance < -0.15:
            confidence *= 0.65
            reasons.append("Carnet d'ordres en contradiction avec le mouvement haussier")
        elif bias == "BEARISH" and imbalance > 0.15:
            confidence *= 0.65
            reasons.append("Carnet d'ordres en contradiction avec le mouvement baissier")
        else:
            reasons.append("Carnet d'ordres non contradictoire")
    if snapshot.get("spread_pct", 99) > 0.15:
        confidence *= 0.5
        reasons.append("Spread élevé : exécution écartée")
    if news_report.get("fresh_items", 0) == 0:
        confidence *= 0.75
        reasons.append("Aucune actualité horodatée récente disponible")
    else:
        reasons.append(f"{news_report['fresh_items']} actualité(s) récente(s) horodatée(s), à vérifier")
    if bias == "NEUTRAL":
        reasons.append("Structure de prix non directionnelle")
    action = bias if bias in ("BULLISH", "BEARISH") and confidence >= settings.min_confidence else "NO_TRADE"
    allowed = action != "NO_TRADE" and snapshot.get("spread_pct", 99) <= 0.15
    return Decision(action, round(confidence, 3), bias,
        "FRESH" if news_report.get("fresh_items", 0) else "MISSING_OR_STALE",
        reasons, settings.max_risk_per_trade_pct, allowed)

def risk_quantity(equity: float, entry: float, stop: float) -> float:
    if equity <= 0 or entry <= 0 or stop <= 0 or entry == stop:
        return 0.0
    risk_cash = equity * settings.max_risk_per_trade_pct / 100
    qty = risk_cash / abs(entry - stop)
    notional_cap_qty = settings.max_notional_usd / entry
    return max(0.0, min(qty, notional_cap_qty))
