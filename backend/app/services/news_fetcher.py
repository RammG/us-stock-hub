import yfinance as yf
from typing import List, Optional
from datetime import datetime
from dateutil import parser as date_parser
import asyncio


class NewsFetcher:
    """Service for fetching news from Yahoo Finance."""

    async def get_stock_news(self, symbol: str, limit: int = 10) -> List[dict]:
        """Get news for a specific stock."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            news = await loop.run_in_executor(None, lambda: ticker.news)

            if not news:
                return []

            processed_news = []
            for item in news[:limit]:
                processed_item = self._process_news_item(item)
                if processed_item:
                    processed_news.append(processed_item)

            return processed_news
        except Exception as e:
            print(f"Error fetching news for {symbol}: {e}")
            return []

    def _process_news_item(self, item: dict) -> Optional[dict]:
        """Process a single news item, handling both old and new yfinance formats."""
        # Check if this is the new format (v1.2.0+) with nested 'content'
        if 'content' in item:
            return self._process_new_format(item)
        else:
            return self._process_old_format(item)

    def _process_new_format(self, item: dict) -> Optional[dict]:
        """Process news item in yfinance v1.2.0+ format."""
        content = item.get('content', {})

        # Parse publication date
        pub_date = None
        pub_date_str = content.get('pubDate')
        if pub_date_str:
            try:
                pub_date = date_parser.parse(pub_date_str)
            except Exception:
                pass

        # Get thumbnail URL
        thumbnail_url = None
        thumbnail = content.get('thumbnail', {})
        if thumbnail:
            resolutions = thumbnail.get('resolutions', [])
            if resolutions and len(resolutions) > 0:
                thumbnail_url = resolutions[0].get('url')
            elif thumbnail.get('originalUrl'):
                thumbnail_url = thumbnail.get('originalUrl')

        # Get canonical URL
        url = None
        canonical = content.get('canonicalUrl', {})
        if canonical:
            url = canonical.get('url')
        if not url:
            click_through = content.get('clickThroughUrl', {})
            if click_through:
                url = click_through.get('url')

        # Get provider name
        provider = content.get('provider', {})
        source = provider.get('displayName', '')

        return {
            "title": content.get('title', ''),
            "summary": content.get('summary', '') or content.get('description', ''),
            "source": source,
            "url": url,
            "published_at": pub_date,
            "thumbnail": thumbnail_url,
            "related_tickers": [],  # Not available in new format
        }

    def _process_old_format(self, item: dict) -> Optional[dict]:
        """Process news item in old yfinance format (pre-v1.2.0)."""
        pub_date = None
        if item.get("providerPublishTime"):
            try:
                pub_date = datetime.fromtimestamp(item.get("providerPublishTime", 0))
            except Exception:
                pass

        thumbnail_url = None
        thumbnail = item.get("thumbnail", {})
        if thumbnail:
            resolutions = thumbnail.get("resolutions", [])
            if resolutions and len(resolutions) > 0:
                thumbnail_url = resolutions[0].get("url")

        return {
            "title": item.get("title", ""),
            "summary": item.get("summary", ""),
            "source": item.get("publisher", ""),
            "url": item.get("link", ""),
            "published_at": pub_date,
            "thumbnail": thumbnail_url,
            "related_tickers": item.get("relatedTickers", []),
        }

    async def get_premarket_news(self, symbols: List[str], limit_per_symbol: int = 5) -> List[dict]:
        """Get pre-market news for multiple symbols."""
        all_news = []
        tasks = [self.get_stock_news(symbol, limit_per_symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        for symbol, result in zip(symbols, results):
            if isinstance(result, list):
                for news_item in result:
                    news_item["stock_symbol"] = symbol
                    all_news.append(news_item)

        # Sort by published date, most recent first
        all_news.sort(
            key=lambda x: x.get("published_at") or datetime.min,
            reverse=True
        )

        return all_news

    async def search_news(self, query: str, limit: int = 20) -> List[dict]:
        """Search for news related to a query."""
        from app.config import settings

        all_news = await self.get_premarket_news(settings.tracked_symbols, limit_per_symbol=5)

        # Filter news that contains the query in title or summary
        query_lower = query.lower()
        filtered_news = [
            news for news in all_news
            if query_lower in news.get("title", "").lower()
            or query_lower in news.get("summary", "").lower()
        ]

        return filtered_news[:limit]
