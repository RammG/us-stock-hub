import yfinance as yf
from typing import List, Optional, Dict
from datetime import datetime, date
import asyncio


class BrokerRatingsService:
    """Service for fetching broker recommendations from Yahoo Finance."""

    async def get_recommendations(self, symbol: str) -> List[dict]:
        """Get broker recommendations for a stock."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)

            # Get recommendations
            recommendations = await loop.run_in_executor(
                None, lambda: ticker.recommendations
            )

            if recommendations is None or recommendations.empty:
                return []

            processed_recs = []
            for index, row in recommendations.iterrows():
                rec_date = index
                if hasattr(rec_date, 'date'):
                    rec_date = rec_date.date()
                elif isinstance(rec_date, str):
                    rec_date = datetime.strptime(rec_date, "%Y-%m-%d").date()

                processed_recs.append({
                    "firm": row.get("Firm", "Unknown"),
                    "rating": row.get("To Grade", row.get("toGrade", "N/A")),
                    "previous_rating": row.get("From Grade", row.get("fromGrade")),
                    "action": row.get("Action", row.get("action", "init")),
                    "date": rec_date,
                })

            # Sort by date, most recent first
            processed_recs.sort(key=lambda x: x["date"], reverse=True)

            return processed_recs[:20]  # Return last 20 recommendations
        except Exception as e:
            print(f"Error fetching recommendations for {symbol}: {e}")
            return []

    async def get_analyst_info(self, symbol: str) -> Optional[dict]:
        """Get analyst target price and recommendations summary."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            info = await loop.run_in_executor(None, lambda: ticker.info)

            return {
                "symbol": symbol,
                "target_mean_price": info.get("targetMeanPrice"),
                "target_high_price": info.get("targetHighPrice"),
                "target_low_price": info.get("targetLowPrice"),
                "target_median_price": info.get("targetMedianPrice"),
                "recommendation_mean": info.get("recommendationMean"),  # 1-5 scale
                "recommendation_key": info.get("recommendationKey"),  # buy, hold, sell
                "number_of_analyst_opinions": info.get("numberOfAnalystOpinions"),
            }
        except Exception as e:
            print(f"Error fetching analyst info for {symbol}: {e}")
            return None

    async def get_earnings_info(self, symbol: str) -> Optional[dict]:
        """Get earnings information."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)
            info = await loop.run_in_executor(None, lambda: ticker.info)

            # Get earnings calendar
            calendar = await loop.run_in_executor(None, lambda: ticker.calendar)

            earnings_date = None
            if calendar is not None and not calendar.empty:
                if "Earnings Date" in calendar.columns:
                    earnings_date = calendar["Earnings Date"].iloc[0]

            return {
                "symbol": symbol,
                "earnings_quarterly_growth": info.get("earningsQuarterlyGrowth"),
                "earnings_growth": info.get("earningsGrowth"),
                "revenue_growth": info.get("revenueGrowth"),
                "trailing_eps": info.get("trailingEps"),
                "forward_eps": info.get("forwardEps"),
                "next_earnings_date": earnings_date,
            }
        except Exception as e:
            print(f"Error fetching earnings info for {symbol}: {e}")
            return None

    async def get_ratings_summary(self, symbols: List[str]) -> Dict[str, dict]:
        """Get ratings summary for multiple stocks."""
        tasks = [self.get_analyst_info(symbol) for symbol in symbols]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        summary = {}
        for symbol, result in zip(symbols, results):
            if isinstance(result, dict):
                summary[symbol] = result

        return summary
