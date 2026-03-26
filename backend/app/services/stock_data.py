import yfinance as yf
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import asyncio
from functools import lru_cache


class StockDataService:
    """Service for fetching stock data from Yahoo Finance."""

    def __init__(self):
        self._cache: Dict[str, dict] = {}
        self._cache_time: Dict[str, datetime] = {}
        self._cache_duration = timedelta(minutes=1)

    def _is_cache_valid(self, symbol: str) -> bool:
        if symbol not in self._cache_time:
            return False
        return datetime.now() - self._cache_time[symbol] < self._cache_duration

    async def get_stock_info(self, symbol: str) -> Optional[dict]:
        """Get current stock information."""
        if self._is_cache_valid(symbol):
            return self._cache.get(symbol)

        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            info = await loop.run_in_executor(None, lambda: ticker.info)

            stock_data = {
                "symbol": symbol,
                "name": info.get("longName") or info.get("shortName", symbol),
                "current_price": info.get("currentPrice") or info.get("regularMarketPrice"),
                "previous_close": info.get("previousClose") or info.get("regularMarketPreviousClose"),
                "volume": info.get("volume") or info.get("regularMarketVolume"),
                "avg_volume": info.get("averageVolume"),
                "market_cap": info.get("marketCap"),
                "day_high": info.get("dayHigh"),
                "day_low": info.get("dayLow"),
                "fifty_two_week_high": info.get("fiftyTwoWeekHigh"),
                "fifty_two_week_low": info.get("fiftyTwoWeekLow"),
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "dividend_yield": info.get("dividendYield"),
                "sector": info.get("sector", "Retail"),
                "industry": info.get("industry"),
            }

            # Calculate price change
            if stock_data["current_price"] and stock_data["previous_close"]:
                change = stock_data["current_price"] - stock_data["previous_close"]
                change_pct = (change / stock_data["previous_close"]) * 100
                stock_data["price_change"] = round(change, 2)
                stock_data["price_change_pct"] = round(change_pct, 2)

            self._cache[symbol] = stock_data
            self._cache_time[symbol] = datetime.now()

            return stock_data
        except Exception as e:
            print(f"Error fetching stock data for {symbol}: {e}")
            return None

    async def get_multiple_stocks(self, symbols: List[str]) -> Dict[str, dict]:
        """Get data for multiple stocks."""
        tasks = [self.get_stock_info(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        stock_data = {}
        for symbol, result in zip(symbols, results):
            if isinstance(result, dict):
                stock_data[symbol] = result

        return stock_data

    async def get_historical_data(
        self, symbol: str, period: str = "1mo", interval: str = "1d"
    ) -> Optional[List[dict]]:
        """Get historical price data."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            hist = await loop.run_in_executor(
                None, lambda: ticker.history(period=period, interval=interval)
            )

            if hist.empty:
                return None

            data = []
            for index, row in hist.iterrows():
                data.append({
                    "date": index.strftime("%Y-%m-%d"),
                    "open": round(row["Open"], 2),
                    "high": round(row["High"], 2),
                    "low": round(row["Low"], 2),
                    "close": round(row["Close"], 2),
                    "volume": int(row["Volume"]),
                })

            return data
        except Exception as e:
            print(f"Error fetching historical data for {symbol}: {e}")
            return None

    async def get_premarket_data(self, symbol: str) -> Optional[dict]:
        """Get pre-market trading data."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            info = await loop.run_in_executor(None, lambda: ticker.info)

            premarket_price = info.get("preMarketPrice")
            premarket_change = info.get("preMarketChange")
            premarket_change_pct = info.get("preMarketChangePercent")

            if premarket_price:
                return {
                    "symbol": symbol,
                    "premarket_price": premarket_price,
                    "premarket_change": premarket_change,
                    "premarket_change_pct": premarket_change_pct,
                    "regular_market_price": info.get("regularMarketPrice"),
                }

            return None
        except Exception as e:
            print(f"Error fetching pre-market data for {symbol}: {e}")
            return None
