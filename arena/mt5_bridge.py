from __future__ import annotations
from .config import settings

class MT5Unavailable(RuntimeError):
    pass

def _module():
    try:
        import MetaTrader5 as mt5
        return mt5
    except ImportError as exc:
        raise MT5Unavailable("MetaTrader5 Python package unavailable; run this connector on a Windows machine with MT5 installed.") from exc

def connect():
    if not settings.mt5_enabled:
        raise MT5Unavailable("MT5 connector disabled in configuration.")
    mt5 = _module()
    kwargs = {}
    if settings.mt5_path: kwargs["path"] = settings.mt5_path
    if settings.mt5_login: kwargs["login"] = int(settings.mt5_login)
    if settings.mt5_password: kwargs["password"] = settings.mt5_password
    if settings.mt5_server: kwargs["server"] = settings.mt5_server
    if not mt5.initialize(**kwargs):
        raise MT5Unavailable(f"MT5 initialize failed: {mt5.last_error()}")
    return mt5

def status():
    mt5 = connect()
    try:
        terminal = mt5.terminal_info()
        account = mt5.account_info()
        return {"connected": terminal is not None, "account_connected": account is not None,
                "trade_allowed": bool(getattr(terminal, "trade_allowed", False)) if terminal else False,
                "execution": "READ_ONLY_FOUNDATION"}
    finally:
        mt5.shutdown()

def get_rates(symbol: str, timeframe: str = "M1", count: int = 60):
    mt5 = connect()
    try:
        tf = getattr(mt5, f"TIMEFRAME_{timeframe.upper()}", None)
        if tf is None:
            raise ValueError("Unsupported MT5 timeframe")
        if not mt5.symbol_select(symbol, True):
            raise MT5Unavailable(f"Cannot select MT5 symbol: {symbol}")
        rates = mt5.copy_rates_from_pos(symbol, tf, 0, count)
        if rates is None or len(rates) == 0:
            raise MT5Unavailable(f"No MT5 rates for {symbol}: {mt5.last_error()}")
        return [[int(r["time"]) * 1000, float(r["open"]), float(r["high"]),
                 float(r["low"]), float(r["close"]), float(r["tick_volume"])] for r in rates]
    finally:
        mt5.shutdown()
