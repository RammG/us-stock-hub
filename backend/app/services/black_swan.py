from typing import List, Optional, Dict
from datetime import datetime, timedelta
from app.config import settings
from app.services.stock_data import StockDataService
from app.services.news_fetcher import NewsFetcher


class BlackSwanDetector:
    """Service for detecting black swan events in stock data."""

    def __init__(self):
        self.stock_service = StockDataService()
        self.news_fetcher = NewsFetcher()

    async def detect_volume_spike(self, symbol: str) -> Optional[dict]:
        """Detect unusual volume spikes (> threshold of average volume)."""
        stock_data = await self.stock_service.get_stock_info(symbol)

        if not stock_data:
            return None

        volume = stock_data.get("volume", 0)
        avg_volume = stock_data.get("avg_volume", 0)

        if not volume or not avg_volume:
            return None

        volume_ratio = volume / avg_volume

        if volume_ratio >= settings.volume_spike_threshold:
            return {
                "type": "volume_spike",
                "symbol": symbol,
                "current_volume": volume,
                "average_volume": avg_volume,
                "volume_ratio": round(volume_ratio, 2),
                "threshold": settings.volume_spike_threshold,
                "severity": self._calculate_severity(volume_ratio, settings.volume_spike_threshold),
                "detected_at": datetime.now(),
                "description": f"Volume spike detected: {volume:,} vs avg {avg_volume:,} ({volume_ratio:.1f}x)",
            }

        return None

    async def detect_price_gap(self, symbol: str) -> Optional[dict]:
        """Detect significant price gaps from previous close."""
        stock_data = await self.stock_service.get_stock_info(symbol)

        if not stock_data:
            return None

        current_price = stock_data.get("current_price")
        previous_close = stock_data.get("previous_close")

        if not current_price or not previous_close:
            return None

        price_change_pct = abs((current_price - previous_close) / previous_close)

        if price_change_pct >= settings.price_gap_threshold:
            direction = "up" if current_price > previous_close else "down"
            return {
                "type": "price_gap",
                "symbol": symbol,
                "current_price": current_price,
                "previous_close": previous_close,
                "price_change_pct": round(price_change_pct * 100, 2),
                "direction": direction,
                "threshold": settings.price_gap_threshold * 100,
                "severity": self._calculate_severity(price_change_pct, settings.price_gap_threshold),
                "detected_at": datetime.now(),
                "description": f"Price gap {direction}: ${previous_close:.2f} -> ${current_price:.2f} ({price_change_pct*100:.1f}%)",
            }

        return None

    async def detect_premarket_movement(self, symbol: str) -> Optional[dict]:
        """Detect significant pre-market price movements."""
        premarket_data = await self.stock_service.get_premarket_data(symbol)

        if not premarket_data:
            return None

        premarket_change_pct = premarket_data.get("premarket_change_pct")

        if premarket_change_pct is None:
            return None

        if abs(premarket_change_pct) >= settings.price_gap_threshold * 100:
            direction = "up" if premarket_change_pct > 0 else "down"
            return {
                "type": "premarket_movement",
                "symbol": symbol,
                "premarket_price": premarket_data.get("premarket_price"),
                "premarket_change_pct": premarket_change_pct,
                "direction": direction,
                "threshold": settings.price_gap_threshold * 100,
                "severity": self._calculate_severity(
                    abs(premarket_change_pct) / 100, settings.price_gap_threshold
                ),
                "detected_at": datetime.now(),
                "description": f"Pre-market movement {direction}: {premarket_change_pct:.1f}%",
            }

        return None

    async def scan_all_symbols(self, symbols: List[str]) -> List[dict]:
        """Scan all symbols for black swan events."""
        events = []

        for symbol in symbols:
            # Check for volume spikes
            volume_event = await self.detect_volume_spike(symbol)
            if volume_event:
                events.append(volume_event)

            # Check for price gaps
            price_event = await self.detect_price_gap(symbol)
            if price_event:
                events.append(price_event)

            # Check for pre-market movements
            premarket_event = await self.detect_premarket_movement(symbol)
            if premarket_event:
                events.append(premarket_event)

        # Sort by severity
        events.sort(key=lambda x: x.get("severity", 0), reverse=True)

        return events

    async def generate_opportunity(self, event: dict) -> dict:
        """Generate an investment opportunity from a black swan event."""
        symbol = event.get("symbol")
        event_type = event.get("type")
        severity = event.get("severity", 50)

        stock_data = await self.stock_service.get_stock_info(symbol)
        current_price = stock_data.get("current_price", 0) if stock_data else 0

        # Calculate target price and stop loss based on event type
        if event_type == "price_gap":
            direction = event.get("direction")
            change_pct = event.get("price_change_pct", 5) / 100

            if direction == "down":
                # Potential rebound opportunity
                target_price = current_price * (1 + change_pct * 0.5)  # Recover 50%
                stop_loss = current_price * (1 - change_pct * 0.3)  # 30% further drop
                opportunity_type = "price_gap_rebound"
            else:
                # Momentum play
                target_price = current_price * (1 + change_pct * 0.3)  # Continue 30%
                stop_loss = current_price * (1 - change_pct * 0.5)  # Pullback 50%
                opportunity_type = "price_gap_momentum"
        else:
            # Default calculation for volume spikes
            target_price = current_price * 1.05  # 5% target
            stop_loss = current_price * 0.97  # 3% stop loss
            opportunity_type = "volume_spike"

        return {
            "stock_symbol": symbol,
            "opportunity_type": opportunity_type,
            "description": event.get("description"),
            "entry_price": round(current_price, 2),
            "target_price": round(target_price, 2),
            "stop_loss": round(stop_loss, 2),
            "score": severity,
            "source_event": event,
            "created_at": datetime.now(),
        }

    def _calculate_severity(self, value: float, threshold: float) -> float:
        """Calculate severity score (0-100) based on how much value exceeds threshold."""
        if value <= threshold:
            return 0

        # Linear scaling from threshold to 2x threshold
        excess = (value - threshold) / threshold
        severity = min(50 + excess * 50, 100)

        return round(severity, 1)
