from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    app_name: str = "Stock News Report"
    database_url: str = "sqlite+aiosqlite:///./stock_news.db"

    # Tracked AI stocks and ETFs
    ai_symbols: List[str] = [
        "NVDA",  # NVIDIA
        "AMD",   # AMD
        "MSFT",  # Microsoft
        "GOOGL", # Alphabet
        "META",  # Meta
        "AMZN",  # Amazon
        "TSM",   # Taiwan Semiconductor
        "AVGO",  # Broadcom
        "ORCL",  # Oracle
        "CRM",   # Salesforce
        "PLTR",  # Palantir
        "SMH",   # VanEck Semiconductor ETF
    ]

    # Tracked retail stocks
    tracked_symbols: List[str] = [
        "COST",  # Costco
        "WMT",   # Walmart
        "TGT",   # Target
        "HD",    # Home Depot
        "LOW",   # Lowe's
        "KR",    # Kroger
        "DG",    # Dollar General
        "DLTR",  # Dollar Tree
    ]

    # Black swan detection thresholds
    volume_spike_threshold: float = 3.0  # 300% of average
    price_gap_threshold: float = 0.05    # 5% price change
    earnings_surprise_threshold: float = 0.10  # 10% surprise

    # Data refresh interval (in seconds)
    refresh_interval: int = 300  # 5 minutes

    # Market hours (Eastern Time)
    market_open_hour: int = 9
    market_open_minute: int = 30
    market_close_hour: int = 16
    market_close_minute: int = 0

    class Config:
        env_file = ".env"


settings = Settings()
