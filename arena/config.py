from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    arena_mode: str = "PAPER"
    live_trading_enabled: bool = False
    live_approval_token: str = ""
    binance_api_key: str = ""
    binance_api_secret: str = ""
    binance_testnet: bool = True
    mt5_enabled: bool = False
    mt5_login: str = ""
    mt5_password: str = ""
    mt5_server: str = ""
    mt5_path: str = ""
    max_daily_loss_pct: float = Field(default=2.0, gt=0, le=10)
    max_risk_per_trade_pct: float = Field(default=0.25, gt=0, le=2)
    max_open_positions: int = Field(default=2, ge=1, le=10)
    max_notional_usd: float = Field(default=100, gt=0)
    min_confidence: float = Field(default=0.72, ge=0.5, le=0.99)
    max_news_age_minutes: int = Field(default=180, ge=5)
    news_feeds: str = "https://www.federalreserve.gov/feeds/press_all.xml,https://www.ecb.europa.eu/rss/press.html,https://www.bankofengland.co.uk/rss/news"

    @property
    def live_allowed(self) -> bool:
        return self.arena_mode.upper() == "LIVE" and self.live_trading_enabled and bool(self.live_approval_token)

settings = Settings()
