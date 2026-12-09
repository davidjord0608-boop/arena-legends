# Arena Legends — Intelligent Trading Platform

Arena Legends is a research-first trading platform for **Binance and MetaTrader 5**. It combines raw market microstructure, price/volume behaviour and timestamped financial news. It does not use RSI, MACD, moving averages or other classic technical indicators.

## Safety status

**This branch is a development foundation, not a validated trading system.** The default mode is PAPER. Live execution is blocked unless explicitly enabled in configuration after the test and review process. No strategy can guarantee profitable trades.

## Architecture

- **FastAPI**: API, health, market snapshots and analysis.
- **Streamlit**: operator dashboard and kill switch view.
- **Binance**: public market data through CCXT; testnet/live credentials are optional.
- **MT5**: optional Python bridge to a locally installed MetaTrader 5 terminal.
- **News**: RSS ingestion with source, publication time and freshness metadata.
- **Decision engine**: explainable scenario score; abstains when evidence is weak, stale or conflicting.
- **Risk layer**: position sizing, daily loss lockout, max exposure and stop-distance checks.
- **Execution layer**: paper adapter by default; live adapter remains gated.

## Quick start

1. Python 3.11+ recommended.
2. Copy `.env.example` to `.env` and configure only the connections you need.
3. Install dependencies: `pip install -r requirements.txt`
4. Start API: `uvicorn arena.api:app --reload`
5. In another terminal: `streamlit run dashboard.py`
6. Run checks: `pytest -q`

The dashboard defaults to paper mode. Binance public market data can work without API keys. MT5 data requires the MT5 terminal and its Python package on a compatible Windows environment.

## Important integration notes

- Never commit API keys, passwords, investor account details or broker credentials.
- Use Binance Spot testnet or MT5 demo first.
- MT5's Python package generally requires Windows and a running, logged-in terminal.
- RSS coverage is indicative, not exhaustive. Add licensed news providers only through their official APIs and terms.
- Headlines are untrusted input. The first version records and summarizes metadata; it does not let a headline directly trigger an order.
- Before any live trading: compile/test the MT5 environment, backtest with realistic fees/slippage, paper trade, inspect logs, and explicitly review risk limits.

## Project status

Foundation scaffold. No profitability claim, broker-specific symbol mapping, execution certification or backtest result is implied.
