from typing import List, Optional, Dict
from datetime import datetime, timedelta
from app.services.stock_data import StockDataService
from app.services.news_fetcher import NewsFetcher


class NewsPriceCorrelator:
    """Service for correlating news events with price movements."""

    SIGNIFICANT_CHANGE_THRESHOLD = 0.02  # 2%
    HIGH_IMPACT_THRESHOLD = 0.03  # 3%

    def __init__(self):
        self.stock_service = StockDataService()
        self.news_fetcher = NewsFetcher()

    async def get_correlated_news(
        self,
        symbol: str,
        limit: int = 20
    ) -> List[dict]:
        """
        Fetch news and correlate each item with price movement.
        Returns news items enriched with price_impact data.
        """
        # 1. Fetch news items
        news_items = await self.news_fetcher.get_stock_news(symbol, limit)

        if not news_items:
            return []

        # 2. Fetch historical data (3mo to cover older news)
        historical_data = await self.stock_service.get_historical_data(
            symbol, period="3mo", interval="1d"
        )

        if not historical_data:
            # Return news without correlation if no history
            for item in news_items:
                item["stock_symbol"] = symbol
                item["price_impact"] = None
            return news_items

        # 3. Build date -> price lookup for efficient correlation
        price_lookup = self._build_price_lookup(historical_data)

        # 4. Correlate each news item with price movement
        correlated_news = []
        for news_item in news_items:
            enhanced_item = self._correlate_news_with_price(
                news_item, price_lookup, symbol
            )
            correlated_news.append(enhanced_item)

        return correlated_news

    def _build_price_lookup(self, historical_data: List[dict]) -> Dict[str, dict]:
        """Build a date-indexed lookup of price data."""
        lookup = {}
        for i, data_point in enumerate(historical_data):
            date_str = data_point["date"]
            lookup[date_str] = {
                **data_point,
                "index": i,
                "next_day": historical_data[i + 1] if i + 1 < len(historical_data) else None
            }
        return lookup

    def _correlate_news_with_price(
        self,
        news_item: dict,
        price_lookup: Dict[str, dict],
        symbol: str
    ) -> dict:
        """
        Correlate a single news item with price movement.
        Adds price_impact fields to the news item.
        """
        enhanced = {**news_item, "stock_symbol": symbol}

        published_at = news_item.get("published_at")
        if not published_at:
            enhanced["price_impact"] = None
            return enhanced

        # Convert to date string for lookup
        if isinstance(published_at, datetime):
            news_date = published_at.strftime("%Y-%m-%d")
        else:
            news_date = str(published_at)[:10]

        # Find the trading day on or after news publication
        price_data = self._find_nearest_trading_day(news_date, price_lookup)

        if not price_data or not price_data.get("next_day"):
            enhanced["price_impact"] = None
            return enhanced

        # Calculate price change from news day close to next day close
        day_close = price_data["close"]
        next_close = price_data["next_day"]["close"]

        price_change = next_close - day_close
        price_change_pct = (price_change / day_close) * 100

        # Determine impact level
        abs_change = abs(price_change_pct) / 100
        if abs_change >= self.HIGH_IMPACT_THRESHOLD:
            impact_level = "high"
        elif abs_change >= self.SIGNIFICANT_CHANGE_THRESHOLD:
            impact_level = "significant"
        else:
            impact_level = "normal"

        enhanced["price_impact"] = {
            "price_change": round(price_change, 2),
            "price_change_pct": round(price_change_pct, 2),
            "direction": "up" if price_change > 0 else "down",
            "impact_level": impact_level,
            "reference_date": price_data["date"],
            "next_date": price_data["next_day"]["date"],
        }

        return enhanced

    def _find_nearest_trading_day(
        self,
        date_str: str,
        price_lookup: Dict[str, dict]
    ) -> Optional[dict]:
        """Find price data for the nearest trading day on or after given date."""
        # Check exact date first
        if date_str in price_lookup:
            return price_lookup[date_str]

        # Look forward up to 5 days (for weekends/holidays)
        try:
            base_date = datetime.strptime(date_str, "%Y-%m-%d")
            for days_forward in range(1, 6):
                check_date = (base_date + timedelta(days=days_forward)).strftime("%Y-%m-%d")
                if check_date in price_lookup:
                    return price_lookup[check_date]
        except ValueError:
            pass

        return None
