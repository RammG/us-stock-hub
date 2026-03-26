import numpy as np
from typing import List, Dict, Optional
from datetime import datetime
from app.services.stock_data import StockDataService


class OpportunityScanner:
    """Service for scanning technical indicators to find trading opportunities."""

    def __init__(self):
        self.stock_service = StockDataService()

    async def get_premarket_movers(self, symbols: List[str]) -> List[dict]:
        """Get pre-market movers with significant price changes."""
        movers = []

        for symbol in symbols:
            try:
                premarket = await self.stock_service.get_premarket_data(symbol)
                if not premarket:
                    continue

                change_pct = premarket.get("premarket_change_pct", 0)
                if change_pct is None:
                    continue

                # Only include significant movers (> 2% change)
                if abs(change_pct) >= 2:
                    stock_info = await self.stock_service.get_stock_info(symbol)
                    current_price = premarket.get("premarket_price") or premarket.get("regular_market_price", 0)

                    signal = "bullish" if change_pct > 0 else "bearish"
                    strength = min(100, abs(change_pct) * 10)

                    movers.append({
                        "symbol": symbol,
                        "name": stock_info.get("name", symbol) if stock_info else symbol,
                        "current_price": round(current_price, 2),
                        "signal_type": "premarket_mover",
                        "signal": signal,
                        "description": f"Pre-market {'up' if change_pct > 0 else 'down'} {abs(change_pct):.1f}%",
                        "score": strength,
                        "timeframe": "short_term",
                        "premarket_change_pct": round(change_pct, 2),
                        "detected_at": datetime.now().isoformat(),
                    })
            except Exception as e:
                print(f"Error getting premarket for {symbol}: {e}")
                continue

        # Sort by absolute change
        movers.sort(key=lambda x: abs(x.get("premarket_change_pct", 0)), reverse=True)
        return movers

    def generate_strategy(self, opp: dict) -> dict:
        """Generate trading strategy recommendations based on the opportunity."""
        signal = opp.get("signal", "neutral")
        signal_type = opp.get("signal_type", "")
        score = opp.get("score", 50)
        timeframe = opp.get("timeframe", "short_term")
        current_price = opp.get("current_price", 0)
        rsi = opp.get("indicators", {}).get("rsi", 50)

        strategy = {
            "recommendation": "",
            "position_type": "",
            "confidence": "medium",
            "option_strategies": [],
            "entry_timing": "",
            "notes": []
        }

        # Determine confidence level
        if score >= 80:
            strategy["confidence"] = "high"
        elif score >= 60:
            strategy["confidence"] = "medium"
        else:
            strategy["confidence"] = "low"

        # Generate strategies based on signal type
        if signal == "bullish":
            strategy["recommendation"] = "BUY"
            strategy["position_type"] = "long"

            if timeframe == "short_term":
                # Short-term bullish strategies
                if signal_type in ["rsi_oversold", "bb_oversold"]:
                    strategy["entry_timing"] = "Enter on confirmation of bounce"
                    strategy["option_strategies"] = [
                        {
                            "name": "Buy Call",
                            "description": f"Buy ATM or slightly OTM call, 2-4 weeks expiry",
                            "risk": "limited to premium",
                            "reward": "unlimited upside"
                        },
                        {
                            "name": "Bull Call Spread",
                            "description": f"Buy ${current_price:.0f} call, sell ${current_price * 1.05:.0f} call",
                            "risk": "limited",
                            "reward": "capped but lower cost"
                        },
                        {
                            "name": "Cash-Secured Put",
                            "description": f"Sell put at ${current_price * 0.95:.0f} strike",
                            "risk": "obligation to buy shares",
                            "reward": "collect premium, buy at discount"
                        }
                    ]
                    strategy["notes"] = [
                        "Wait for RSI to turn up before entry",
                        "Consider scaling into position",
                        "Set stop loss below recent low"
                    ]

                elif signal_type == "ema_crossover":
                    strategy["entry_timing"] = "Enter on pullback to EMA 10"
                    strategy["option_strategies"] = [
                        {
                            "name": "Buy Call",
                            "description": "Buy ATM call, 3-4 weeks expiry",
                            "risk": "limited to premium",
                            "reward": "unlimited upside"
                        },
                        {
                            "name": "Call Debit Spread",
                            "description": "Lower cost directional play",
                            "risk": "limited",
                            "reward": "capped"
                        }
                    ]
                    strategy["notes"] = [
                        "Crossover confirms momentum shift",
                        "Volume should confirm the move"
                    ]

                elif signal_type == "premarket_mover":
                    strategy["entry_timing"] = "Watch first 30 min, enter on breakout"
                    strategy["option_strategies"] = [
                        {
                            "name": "Buy Call (momentum)",
                            "description": "Buy OTM call for leverage, same week expiry",
                            "risk": "high - time decay",
                            "reward": "high leverage on continuation"
                        },
                        {
                            "name": "Stock + Covered Call",
                            "description": "Buy shares, sell weekly call for income",
                            "risk": "full stock risk",
                            "reward": "premium + limited upside"
                        }
                    ]
                    strategy["notes"] = [
                        "Pre-market moves can reverse at open",
                        "Wait for market open confirmation",
                        "Higher IV means expensive options"
                    ]

                elif signal_type == "volume_spike":
                    strategy["entry_timing"] = "Monitor for breakout direction"
                    strategy["option_strategies"] = [
                        {
                            "name": "Long Straddle",
                            "description": "Buy ATM call + put for big move either way",
                            "risk": "premium paid",
                            "reward": "unlimited if big move"
                        }
                    ]
                    strategy["notes"] = [
                        "Volume spike suggests incoming volatility",
                        "Direction unclear - consider straddle"
                    ]

            else:  # Long-term bullish
                strategy["entry_timing"] = "Enter on pullback to support"
                strategy["option_strategies"] = [
                    {
                        "name": "Buy LEAPS Call",
                        "description": f"Buy deep ITM call, 6-12 months expiry",
                        "risk": "limited to premium",
                        "reward": "stock-like exposure with less capital"
                    },
                    {
                        "name": "Poor Man's Covered Call",
                        "description": "Buy LEAPS, sell monthly calls against it",
                        "risk": "LEAPS premium",
                        "reward": "generate income while holding"
                    },
                    {
                        "name": "Buy Stock",
                        "description": "Direct equity ownership",
                        "risk": "full downside",
                        "reward": "unlimited upside + dividends"
                    }
                ]
                strategy["notes"] = [
                    "Strong trend favors holding longer",
                    "Consider DCA approach",
                    "LEAPS provide leverage with time"
                ]

        elif signal == "bearish":
            strategy["recommendation"] = "SELL / SHORT"
            strategy["position_type"] = "short"

            if timeframe == "short_term":
                if signal_type in ["rsi_overbought", "bb_overbought"]:
                    strategy["entry_timing"] = "Enter on confirmation of reversal"
                    strategy["option_strategies"] = [
                        {
                            "name": "Buy Put",
                            "description": "Buy ATM or slightly OTM put, 2-4 weeks expiry",
                            "risk": "limited to premium",
                            "reward": "profits from decline"
                        },
                        {
                            "name": "Bear Put Spread",
                            "description": f"Buy ${current_price:.0f} put, sell ${current_price * 0.95:.0f} put",
                            "risk": "limited",
                            "reward": "capped but lower cost"
                        },
                        {
                            "name": "Sell Call Credit Spread",
                            "description": f"Sell ${current_price * 1.02:.0f} call, buy ${current_price * 1.07:.0f} call",
                            "risk": "limited",
                            "reward": "collect premium, profit if stays below"
                        }
                    ]
                    strategy["notes"] = [
                        "Wait for RSI to turn down",
                        "Overbought can stay overbought",
                        "Use spreads to reduce cost"
                    ]

                elif signal_type == "premarket_mover":
                    strategy["entry_timing"] = "Watch for gap fill at open"
                    strategy["option_strategies"] = [
                        {
                            "name": "Buy Put",
                            "description": "Buy ATM put for gap fill play",
                            "risk": "limited to premium",
                            "reward": "profits from decline"
                        }
                    ]
                    strategy["notes"] = [
                        "Gap downs often see relief bounce",
                        "Consider waiting for bounce to short"
                    ]

            else:  # Long-term bearish
                strategy["entry_timing"] = "Enter on rally to resistance"
                strategy["option_strategies"] = [
                    {
                        "name": "Buy LEAPS Put",
                        "description": "Buy put 6-12 months out",
                        "risk": "limited to premium",
                        "reward": "profits from extended decline"
                    },
                    {
                        "name": "Bear Call Spread",
                        "description": "Sell call spread for income",
                        "risk": "limited",
                        "reward": "collect premium"
                    },
                    {
                        "name": "Protective Put (if holding)",
                        "description": "Buy put to hedge existing position",
                        "risk": "premium cost",
                        "reward": "insurance against decline"
                    }
                ]
                strategy["notes"] = [
                    "Downtrends can persist longer than expected",
                    "Consider hedging rather than shorting",
                    "Watch for trend reversal signals"
                ]

        else:  # Neutral
            strategy["recommendation"] = "WAIT / HEDGE"
            strategy["position_type"] = "neutral"
            strategy["entry_timing"] = "Wait for directional clarity"
            strategy["option_strategies"] = [
                {
                    "name": "Iron Condor",
                    "description": "Sell OTM put spread + call spread",
                    "risk": "limited",
                    "reward": "profit from range-bound movement"
                },
                {
                    "name": "Long Straddle",
                    "description": "Buy ATM call + put",
                    "risk": "premium paid",
                    "reward": "profit from big move either way"
                }
            ]
            strategy["notes"] = [
                "High volume suggests incoming move",
                "Wait for direction before taking position"
            ]

        return strategy

    async def scan_short_term(self, symbols: List[str]) -> List[dict]:
        """
        Scan for short-term opportunities (days to weeks).
        Signals: RSI extremes, Bollinger Band touches, volume spikes, EMA crossovers.
        """
        opportunities = []

        for symbol in symbols:
            try:
                # Get historical data (1 month for short-term analysis)
                history = await self.stock_service.get_historical_data(
                    symbol, period="1mo", interval="1d"
                )
                if not history or len(history) < 20:
                    continue

                stock_info = await self.stock_service.get_stock_info(symbol)
                if not stock_info:
                    continue

                closes = [d["close"] for d in history]
                volumes = [d["volume"] for d in history]
                current_price = closes[-1]

                # Calculate indicators
                rsi = self._calculate_rsi(closes, 14)
                ema_10 = self._calculate_ema(closes, 10)
                ema_25 = self._calculate_ema(closes, 25)
                bb_upper, bb_middle, bb_lower = self._calculate_bollinger_bands(closes, 20)
                avg_volume = np.mean(volumes[-20:])
                current_volume = volumes[-1]
                volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0

                # Check for short-term signals
                signals = []

                # RSI oversold (< 30) - potential bounce
                if rsi < 30:
                    signals.append({
                        "type": "rsi_oversold",
                        "signal": "bullish",
                        "description": f"RSI at {rsi:.1f} - Oversold condition",
                        "strength": min(100, (30 - rsi) * 5)
                    })

                # RSI overbought (> 70) - potential pullback
                if rsi > 70:
                    signals.append({
                        "type": "rsi_overbought",
                        "signal": "bearish",
                        "description": f"RSI at {rsi:.1f} - Overbought condition",
                        "strength": min(100, (rsi - 70) * 5)
                    })

                # Price below lower Bollinger Band
                if current_price < bb_lower:
                    pct_below = ((bb_lower - current_price) / bb_lower) * 100
                    signals.append({
                        "type": "bb_oversold",
                        "signal": "bullish",
                        "description": f"Price {pct_below:.1f}% below Bollinger Band",
                        "strength": min(100, pct_below * 20)
                    })

                # Price above upper Bollinger Band
                if current_price > bb_upper:
                    pct_above = ((current_price - bb_upper) / bb_upper) * 100
                    signals.append({
                        "type": "bb_overbought",
                        "signal": "bearish",
                        "description": f"Price {pct_above:.1f}% above Bollinger Band",
                        "strength": min(100, pct_above * 20)
                    })

                # Volume spike (> 2x average)
                if volume_ratio > 2:
                    signals.append({
                        "type": "volume_spike",
                        "signal": "neutral",
                        "description": f"Volume {volume_ratio:.1f}x average - unusual activity",
                        "strength": min(100, volume_ratio * 20)
                    })

                # EMA 10/25 crossover
                if len(ema_10) >= 2 and len(ema_25) >= 2:
                    # Bullish crossover (EMA 10 crosses above EMA 25)
                    if ema_10[-2] < ema_25[-2] and ema_10[-1] > ema_25[-1]:
                        signals.append({
                            "type": "ema_crossover",
                            "signal": "bullish",
                            "description": "EMA 10 crossed above EMA 25",
                            "strength": 70
                        })
                    # Bearish crossover
                    elif ema_10[-2] > ema_25[-2] and ema_10[-1] < ema_25[-1]:
                        signals.append({
                            "type": "ema_crossover",
                            "signal": "bearish",
                            "description": "EMA 10 crossed below EMA 25",
                            "strength": 70
                        })

                # Create opportunity for each signal
                for signal in signals:
                    opp = self._create_opportunity(
                        symbol=symbol,
                        stock_info=stock_info,
                        signal=signal,
                        current_price=current_price,
                        timeframe="short_term",
                        rsi=rsi,
                        bb_lower=bb_lower,
                        bb_upper=bb_upper
                    )
                    opportunities.append(opp)

            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                continue

        # Add premarket movers
        premarket_movers = await self.get_premarket_movers(symbols)
        for mover in premarket_movers:
            # Add strategy and other fields
            mover["entry_price"] = mover["current_price"]
            if mover["signal"] == "bullish":
                mover["target_price"] = round(mover["current_price"] * 1.05, 2)
                mover["stop_loss"] = round(mover["current_price"] * 0.97, 2)
            else:
                mover["target_price"] = round(mover["current_price"] * 0.95, 2)
                mover["stop_loss"] = round(mover["current_price"] * 1.03, 2)
            mover["risk_reward"] = 1.67
            mover["indicators"] = {"premarket_change": mover["premarket_change_pct"]}
            mover["strategy"] = self.generate_strategy(mover)
            opportunities.append(mover)

        # Sort by score descending
        opportunities.sort(key=lambda x: x.get("score", 0), reverse=True)
        return opportunities

    async def scan_long_term(self, symbols: List[str]) -> List[dict]:
        """
        Scan for long-term opportunities (weeks to months).
        Signals: Golden/Death Cross, trend direction, RSI divergence.
        """
        opportunities = []

        for symbol in symbols:
            try:
                # Get historical data (6 months for long-term analysis)
                history = await self.stock_service.get_historical_data(
                    symbol, period="6mo", interval="1d"
                )
                if not history or len(history) < 100:
                    continue

                stock_info = await self.stock_service.get_stock_info(symbol)
                if not stock_info:
                    continue

                closes = [d["close"] for d in history]
                current_price = closes[-1]

                # Calculate long-term indicators
                ema_50 = self._calculate_ema(closes, 50)
                ema_100 = self._calculate_ema(closes, 100)
                ema_200 = self._calculate_ema(closes, 200) if len(closes) >= 200 else None
                rsi = self._calculate_rsi(closes, 14)

                signals = []

                # Golden Cross (EMA 50 crosses above EMA 100)
                if len(ema_50) >= 2 and len(ema_100) >= 2:
                    if ema_50[-2] < ema_100[-2] and ema_50[-1] > ema_100[-1]:
                        signals.append({
                            "type": "golden_cross",
                            "signal": "bullish",
                            "description": "Golden Cross - EMA 50 crossed above EMA 100",
                            "strength": 85
                        })

                # Death Cross (EMA 50 crosses below EMA 100)
                if len(ema_50) >= 2 and len(ema_100) >= 2:
                    if ema_50[-2] > ema_100[-2] and ema_50[-1] < ema_100[-1]:
                        signals.append({
                            "type": "death_cross",
                            "signal": "bearish",
                            "description": "Death Cross - EMA 50 crossed below EMA 100",
                            "strength": 85
                        })

                # Strong uptrend (price above EMA 50, 100)
                if ema_50 and ema_100:
                    if current_price > ema_50[-1] > ema_100[-1]:
                        pct_above = ((current_price - ema_100[-1]) / ema_100[-1]) * 100
                        if pct_above > 5:
                            signals.append({
                                "type": "strong_uptrend",
                                "signal": "bullish",
                                "description": f"Strong uptrend - {pct_above:.1f}% above EMA 100",
                                "strength": min(90, 50 + pct_above * 2)
                            })

                # Strong downtrend (price below EMA 50, 100)
                if ema_50 and ema_100:
                    if current_price < ema_50[-1] < ema_100[-1]:
                        pct_below = ((ema_100[-1] - current_price) / ema_100[-1]) * 100
                        if pct_below > 5:
                            signals.append({
                                "type": "strong_downtrend",
                                "signal": "bearish",
                                "description": f"Strong downtrend - {pct_below:.1f}% below EMA 100",
                                "strength": min(90, 50 + pct_below * 2)
                            })

                # Trend reversal setup (price near EMA 100 with RSI extreme)
                if ema_100:
                    pct_from_ema = abs((current_price - ema_100[-1]) / ema_100[-1]) * 100
                    if pct_from_ema < 3:  # Price near EMA 100
                        if rsi < 35:
                            signals.append({
                                "type": "reversal_setup",
                                "signal": "bullish",
                                "description": f"Potential reversal - Price at EMA 100 support, RSI {rsi:.0f}",
                                "strength": 75
                            })
                        elif rsi > 65:
                            signals.append({
                                "type": "reversal_setup",
                                "signal": "bearish",
                                "description": f"Potential reversal - Price at EMA 100 resistance, RSI {rsi:.0f}",
                                "strength": 75
                            })

                # Create opportunity for each signal
                for signal in signals:
                    opp = self._create_opportunity(
                        symbol=symbol,
                        stock_info=stock_info,
                        signal=signal,
                        current_price=current_price,
                        timeframe="long_term",
                        rsi=rsi,
                        ema_100=ema_100[-1] if ema_100 else None
                    )
                    opportunities.append(opp)

            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                continue

        # Sort by score descending
        opportunities.sort(key=lambda x: x.get("score", 0), reverse=True)
        return opportunities

    def _calculate_rsi(self, closes: List[float], period: int = 14) -> float:
        """Calculate RSI indicator."""
        if len(closes) < period + 1:
            return 50.0

        deltas = np.diff(closes)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.mean(gains[-period:])
        avg_loss = np.mean(losses[-period:])

        if avg_loss == 0:
            return 100.0

        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _calculate_ema(self, closes: List[float], period: int) -> List[float]:
        """Calculate EMA indicator."""
        if len(closes) < period:
            return []

        multiplier = 2 / (period + 1)
        ema = [np.mean(closes[:period])]

        for price in closes[period:]:
            ema.append((price - ema[-1]) * multiplier + ema[-1])

        return ema

    def _calculate_bollinger_bands(
        self, closes: List[float], period: int = 20, std_dev: float = 2.0
    ) -> tuple:
        """Calculate Bollinger Bands."""
        if len(closes) < period:
            return closes[-1], closes[-1], closes[-1]

        sma = np.mean(closes[-period:])
        std = np.std(closes[-period:])

        upper = sma + (std * std_dev)
        lower = sma - (std * std_dev)

        return upper, sma, lower

    def _create_opportunity(
        self,
        symbol: str,
        stock_info: dict,
        signal: dict,
        current_price: float,
        timeframe: str,
        **indicators
    ) -> dict:
        """Create a structured opportunity object."""
        # Calculate entry, target, and stop loss based on signal
        is_bullish = signal["signal"] == "bullish"

        if timeframe == "short_term":
            # Tighter targets for short-term
            target_pct = 0.05 if is_bullish else -0.05  # 5% target
            stop_pct = -0.03 if is_bullish else 0.03    # 3% stop
        else:
            # Wider targets for long-term
            target_pct = 0.15 if is_bullish else -0.15  # 15% target
            stop_pct = -0.07 if is_bullish else 0.07    # 7% stop

        target_price = current_price * (1 + target_pct)
        stop_loss = current_price * (1 + stop_pct)

        opp = {
            "symbol": symbol,
            "name": stock_info.get("name", symbol),
            "current_price": round(current_price, 2),
            "signal_type": signal["type"],
            "signal": signal["signal"],
            "description": signal["description"],
            "score": signal["strength"],
            "timeframe": timeframe,
            "entry_price": round(current_price, 2),
            "target_price": round(target_price, 2),
            "stop_loss": round(stop_loss, 2),
            "risk_reward": round(abs(target_pct / stop_pct), 2),
            "indicators": {
                "rsi": round(indicators.get("rsi", 50), 1),
                **{k: round(v, 2) if isinstance(v, float) else v
                   for k, v in indicators.items() if k != "rsi" and v is not None}
            },
            "detected_at": datetime.now().isoformat(),
        }

        # Add strategy recommendations
        opp["strategy"] = self.generate_strategy(opp)

        return opp
