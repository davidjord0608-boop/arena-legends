from arena.decision import risk_quantity, make_decision
from arena.execution import get_executor

def test_risk_quantity_is_capped():
    qty = risk_quantity(1000, 100, 99)
    assert 0 < qty <= 1.0

def test_neutral_market_does_not_trade():
    d = make_decision({"bias":"NEUTRAL","confidence":0.9},
        {"spread_pct":0.01,"orderbook_imbalance":0.0},
        {"fresh_items":3})
    assert d.action == "NO_TRADE"
    assert not d.allowed_to_execute

def test_execution_defaults_to_paper():
    assert get_executor().__class__.__name__ == "PaperExecutor"
