import yfinance as yf
import numpy as np
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta


class ChartAnalyzer:
    """Service for analyzing stock charts and identifying technical patterns."""

    async def analyze(self, symbol: str) -> Dict:
        """Perform comprehensive technical analysis on a stock."""
        try:
            loop = asyncio.get_event_loop()
            ticker = yf.Ticker(symbol)

            # Get 6 months of daily data for pattern analysis
            hist = await loop.run_in_executor(
                None, lambda: ticker.history(period="6mo", interval="1d")
            )

            if hist.empty or len(hist) < 20:
                return {"symbol": symbol, "error": "Insufficient data", "patterns": [], "signals": []}

            # Get current info
            info = await loop.run_in_executor(None, lambda: ticker.info)

            # Calculate indicators
            close = hist['Close'].values
            high = hist['High'].values
            low = hist['Low'].values
            volume = hist['Volume'].values

            # Technical indicators
            sma_20 = self._sma(close, 20)
            sma_50 = self._sma(close, 50)
            ema_10 = self._ema(close, 10)
            ema_25 = self._ema(close, 25)
            rsi = self._rsi(close, 14)
            bb_upper, bb_middle, bb_lower = self._bollinger_bands(close, 20, 2)
            macd, signal, macd_hist = self._macd(close)

            patterns = []
            signals = []

            # Current values
            current_price = close[-1]
            current_rsi = rsi[-1] if len(rsi) > 0 else None
            current_volume = volume[-1]
            avg_volume = np.mean(volume[-20:])

            # 1. RSI Analysis
            if current_rsi is not None:
                if current_rsi > 70:
                    signals.append({
                        "type": "RSI",
                        "signal": "bearish",
                        "title": "RSI Overbought",
                        "description": f"RSI at {current_rsi:.1f} indicates overbought conditions. Price may face resistance or pullback.",
                        "value": round(current_rsi, 1)
                    })
                elif current_rsi < 30:
                    signals.append({
                        "type": "RSI",
                        "signal": "bullish",
                        "title": "RSI Oversold",
                        "description": f"RSI at {current_rsi:.1f} indicates oversold conditions. Potential bounce opportunity.",
                        "value": round(current_rsi, 1)
                    })
                elif 40 <= current_rsi <= 60:
                    signals.append({
                        "type": "RSI",
                        "signal": "neutral",
                        "title": "RSI Neutral",
                        "description": f"RSI at {current_rsi:.1f} is in neutral territory.",
                        "value": round(current_rsi, 1)
                    })

            # 2. Bollinger Band Analysis
            if len(bb_upper) > 0:
                bb_position = (current_price - bb_lower[-1]) / (bb_upper[-1] - bb_lower[-1]) * 100

                if current_price > bb_upper[-1]:
                    signals.append({
                        "type": "Bollinger",
                        "signal": "bearish",
                        "title": "Price Above Upper Band",
                        "description": f"Price trading above upper Bollinger Band. Extended move, watch for mean reversion.",
                        "value": round(bb_position, 1)
                    })
                elif current_price < bb_lower[-1]:
                    signals.append({
                        "type": "Bollinger",
                        "signal": "bullish",
                        "title": "Price Below Lower Band",
                        "description": f"Price trading below lower Bollinger Band. Potential oversold bounce.",
                        "value": round(bb_position, 1)
                    })

                # Bollinger Band squeeze (low volatility)
                bb_width = (bb_upper[-1] - bb_lower[-1]) / bb_middle[-1] * 100
                avg_bb_width = np.mean([(bb_upper[i] - bb_lower[i]) / bb_middle[i] * 100
                                        for i in range(-20, 0) if i < len(bb_upper)])
                if bb_width < avg_bb_width * 0.7:
                    signals.append({
                        "type": "Bollinger",
                        "signal": "neutral",
                        "title": "Bollinger Squeeze",
                        "description": "Bands are contracting - low volatility. Breakout may be imminent.",
                        "value": round(bb_width, 2)
                    })

            # 3. Moving Average Analysis
            if len(sma_20) > 1 and len(sma_50) > 1:
                # Golden Cross / Death Cross
                if sma_20[-2] < sma_50[-2] and sma_20[-1] > sma_50[-1]:
                    patterns.append({
                        "type": "Golden Cross",
                        "signal": "bullish",
                        "title": "Golden Cross Forming",
                        "description": "20-day SMA crossed above 50-day SMA. Classic bullish signal indicating potential uptrend."
                    })
                elif sma_20[-2] > sma_50[-2] and sma_20[-1] < sma_50[-1]:
                    patterns.append({
                        "type": "Death Cross",
                        "signal": "bearish",
                        "title": "Death Cross Forming",
                        "description": "20-day SMA crossed below 50-day SMA. Classic bearish signal indicating potential downtrend."
                    })

                # Price vs MA position
                if current_price > sma_20[-1] > sma_50[-1]:
                    signals.append({
                        "type": "Trend",
                        "signal": "bullish",
                        "title": "Bullish Trend Structure",
                        "description": "Price > 20 SMA > 50 SMA. Healthy uptrend structure in place."
                    })
                elif current_price < sma_20[-1] < sma_50[-1]:
                    signals.append({
                        "type": "Trend",
                        "signal": "bearish",
                        "title": "Bearish Trend Structure",
                        "description": "Price < 20 SMA < 50 SMA. Downtrend structure in place."
                    })

            # 4. MACD Analysis
            if len(macd_hist) > 1:
                if macd_hist[-2] < 0 and macd_hist[-1] > 0:
                    signals.append({
                        "type": "MACD",
                        "signal": "bullish",
                        "title": "MACD Bullish Crossover",
                        "description": "MACD crossed above signal line. Momentum turning bullish."
                    })
                elif macd_hist[-2] > 0 and macd_hist[-1] < 0:
                    signals.append({
                        "type": "MACD",
                        "signal": "bearish",
                        "title": "MACD Bearish Crossover",
                        "description": "MACD crossed below signal line. Momentum turning bearish."
                    })

            # 5. Volume Analysis
            if current_volume > avg_volume * 1.5:
                vol_signal = "bullish" if close[-1] > close[-2] else "bearish"
                signals.append({
                    "type": "Volume",
                    "signal": vol_signal,
                    "title": "High Volume Day",
                    "description": f"Volume {current_volume/avg_volume:.1f}x average. Strong conviction in the move.",
                    "value": round(current_volume / avg_volume, 1)
                })

            # 6. Pattern Detection
            # Check for consecutive up/down days
            up_days, down_days = self._count_consecutive_days(close)
            if up_days >= 5:
                patterns.append({
                    "type": "Momentum",
                    "signal": "bullish",
                    "title": f"{up_days} Consecutive Up Days",
                    "description": f"Stock has risen {up_days} days in a row. Strong momentum but may be extended."
                })
            elif down_days >= 5:
                patterns.append({
                    "type": "Momentum",
                    "signal": "bearish",
                    "title": f"{down_days} Consecutive Down Days",
                    "description": f"Stock has fallen {down_days} days in a row. Oversold bounce possible."
                })

            # 7. Support/Resistance levels
            support, resistance = self._find_support_resistance(close, high, low)

            # 8. Flag Pattern Detection
            flag = self._detect_flag_pattern(close, high, low, volume)
            if flag:
                patterns.append(flag)

            # 9. Cup and Handle Detection
            cup = self._detect_cup_pattern(close)
            if cup:
                patterns.append(cup)

            # 10. Double Top/Bottom
            double = self._detect_double_pattern(close, high, low)
            if double:
                patterns.append(double)

            # 11. 52-week high/low proximity
            high_52w = info.get('fiftyTwoWeekHigh')
            low_52w = info.get('fiftyTwoWeekLow')
            if high_52w and current_price > high_52w * 0.95:
                signals.append({
                    "type": "Price Level",
                    "signal": "bullish",
                    "title": "Near 52-Week High",
                    "description": f"Trading within 5% of 52-week high (${high_52w:.2f}). Breakout potential."
                })
            elif low_52w and current_price < low_52w * 1.05:
                signals.append({
                    "type": "Price Level",
                    "signal": "bearish",
                    "title": "Near 52-Week Low",
                    "description": f"Trading within 5% of 52-week low (${low_52w:.2f}). Support test."
                })

            # Generate summary
            bullish_count = sum(1 for s in signals + patterns if s.get('signal') == 'bullish')
            bearish_count = sum(1 for s in signals + patterns if s.get('signal') == 'bearish')

            if bullish_count > bearish_count + 2:
                overall = "bullish"
                summary = "Technical indicators are predominantly bullish. Multiple signals suggest upward momentum."
            elif bearish_count > bullish_count + 2:
                overall = "bearish"
                summary = "Technical indicators are predominantly bearish. Caution advised."
            else:
                overall = "neutral"
                summary = "Mixed signals across indicators. Wait for clearer direction or trade cautiously."

            return {
                "symbol": symbol,
                "current_price": round(current_price, 2),
                "overall_signal": overall,
                "summary": summary,
                "bullish_signals": bullish_count,
                "bearish_signals": bearish_count,
                "patterns": patterns,
                "signals": signals,
                "support_levels": [round(s, 2) for s in support[:3]],
                "resistance_levels": [round(r, 2) for r in resistance[:3]],
                "indicators": {
                    "rsi": round(current_rsi, 1) if current_rsi else None,
                    "sma_20": round(sma_20[-1], 2) if len(sma_20) > 0 else None,
                    "sma_50": round(sma_50[-1], 2) if len(sma_50) > 0 else None,
                    "ema_10": round(ema_10[-1], 2) if len(ema_10) > 0 else None,
                    "bb_upper": round(bb_upper[-1], 2) if len(bb_upper) > 0 else None,
                    "bb_lower": round(bb_lower[-1], 2) if len(bb_lower) > 0 else None,
                },
                "analyzed_at": datetime.utcnow().isoformat()
            }

        except Exception as e:
            print(f"Error analyzing {symbol}: {e}")
            return {"symbol": symbol, "error": str(e), "patterns": [], "signals": []}

    def _sma(self, data: np.ndarray, period: int) -> np.ndarray:
        """Simple Moving Average."""
        if len(data) < period:
            return np.array([])
        return np.convolve(data, np.ones(period)/period, mode='valid')

    def _ema(self, data: np.ndarray, period: int) -> np.ndarray:
        """Exponential Moving Average."""
        if len(data) < period:
            return np.array([])
        ema = np.zeros(len(data))
        multiplier = 2 / (period + 1)
        ema[period-1] = np.mean(data[:period])
        for i in range(period, len(data)):
            ema[i] = (data[i] - ema[i-1]) * multiplier + ema[i-1]
        return ema[period-1:]

    def _rsi(self, data: np.ndarray, period: int = 14) -> np.ndarray:
        """Relative Strength Index."""
        if len(data) < period + 1:
            return np.array([])

        deltas = np.diff(data)
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)

        avg_gain = np.convolve(gains, np.ones(period)/period, mode='valid')
        avg_loss = np.convolve(losses, np.ones(period)/period, mode='valid')

        rs = np.divide(avg_gain, avg_loss, out=np.zeros_like(avg_gain), where=avg_loss!=0)
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def _bollinger_bands(self, data: np.ndarray, period: int = 20, std_dev: int = 2):
        """Bollinger Bands."""
        if len(data) < period:
            return np.array([]), np.array([]), np.array([])

        sma = self._sma(data, period)
        rolling_std = np.array([np.std(data[i:i+period]) for i in range(len(data)-period+1)])

        upper = sma + (rolling_std * std_dev)
        lower = sma - (rolling_std * std_dev)

        return upper, sma, lower

    def _macd(self, data: np.ndarray, fast: int = 12, slow: int = 26, signal_period: int = 9):
        """MACD indicator."""
        if len(data) < slow:
            return np.array([]), np.array([]), np.array([])

        ema_fast = self._ema(data, fast)
        ema_slow = self._ema(data, slow)

        # Align arrays
        diff = len(ema_fast) - len(ema_slow)
        if diff > 0:
            ema_fast = ema_fast[diff:]

        macd_line = ema_fast - ema_slow
        signal_line = self._ema(macd_line, signal_period)

        # Align for histogram
        diff = len(macd_line) - len(signal_line)
        if diff > 0:
            macd_line = macd_line[diff:]

        histogram = macd_line - signal_line

        return macd_line, signal_line, histogram

    def _count_consecutive_days(self, close: np.ndarray) -> tuple:
        """Count consecutive up or down days."""
        up_days = 0
        down_days = 0

        for i in range(len(close)-1, 0, -1):
            if close[i] > close[i-1]:
                if down_days > 0:
                    break
                up_days += 1
            elif close[i] < close[i-1]:
                if up_days > 0:
                    break
                down_days += 1
            else:
                break

        return up_days, down_days

    def _find_support_resistance(self, close: np.ndarray, high: np.ndarray, low: np.ndarray):
        """Find support and resistance levels."""
        # Use recent pivot points
        supports = []
        resistances = []

        for i in range(2, len(close)-2):
            # Local minimum (support)
            if low[i] < low[i-1] and low[i] < low[i-2] and low[i] < low[i+1] and low[i] < low[i+2]:
                supports.append(low[i])
            # Local maximum (resistance)
            if high[i] > high[i-1] and high[i] > high[i-2] and high[i] > high[i+1] and high[i] > high[i+2]:
                resistances.append(high[i])

        # Sort and get recent levels
        supports.sort()
        resistances.sort(reverse=True)

        return supports[-5:] if supports else [], resistances[:5] if resistances else []

    def _detect_flag_pattern(self, close: np.ndarray, high: np.ndarray, low: np.ndarray, volume: np.ndarray) -> Optional[Dict]:
        """Detect bull or bear flag patterns."""
        if len(close) < 30:
            return None

        # Look for flag in last 30 days
        recent = close[-30:]

        # Find the pole (strong move)
        max_idx = np.argmax(recent[:15])
        min_idx = np.argmin(recent[:15])

        pole_move = (recent[max_idx] - recent[min_idx]) / recent[min_idx] * 100

        if abs(pole_move) > 10:  # At least 10% move for the pole
            # Check for consolidation (flag part)
            flag_part = recent[15:]
            flag_range = (np.max(flag_part) - np.min(flag_part)) / np.mean(flag_part) * 100

            if flag_range < 5:  # Tight consolidation
                if pole_move > 0:
                    return {
                        "type": "Bull Flag",
                        "signal": "bullish",
                        "title": "Bull Flag Pattern",
                        "description": "Strong upward move followed by tight consolidation. Potential continuation pattern - watch for breakout above flag."
                    }
                else:
                    return {
                        "type": "Bear Flag",
                        "signal": "bearish",
                        "title": "Bear Flag Pattern",
                        "description": "Strong downward move followed by consolidation. Potential continuation pattern - watch for breakdown below flag."
                    }

        return None

    def _detect_cup_pattern(self, close: np.ndarray) -> Optional[Dict]:
        """Detect cup and handle pattern."""
        if len(close) < 60:
            return None

        # Look for U-shape in last 60 days
        recent = close[-60:]

        left_high = np.max(recent[:15])
        middle_low = np.min(recent[15:45])
        right_high = np.max(recent[45:])

        # Cup characteristics
        left_drop = (left_high - middle_low) / left_high * 100
        right_rise = (right_high - middle_low) / middle_low * 100

        if left_drop > 10 and right_rise > 10:
            if abs(left_high - right_high) / left_high < 0.05:  # Rim levels similar
                return {
                    "type": "Cup Pattern",
                    "signal": "bullish",
                    "title": "Cup Formation Detected",
                    "description": "U-shaped recovery pattern forming. If price breaks above the rim, could signal continuation higher."
                }

        return None

    def _detect_double_pattern(self, close: np.ndarray, high: np.ndarray, low: np.ndarray) -> Optional[Dict]:
        """Detect double top or double bottom patterns."""
        if len(close) < 40:
            return None

        recent_high = high[-40:]
        recent_low = low[-40:]

        # Find peaks for double top
        peaks = []
        for i in range(3, len(recent_high)-3):
            if recent_high[i] > max(recent_high[i-3:i]) and recent_high[i] > max(recent_high[i+1:i+4]):
                peaks.append((i, recent_high[i]))

        if len(peaks) >= 2:
            last_two = peaks[-2:]
            if abs(last_two[0][1] - last_two[1][1]) / last_two[0][1] < 0.02:  # Within 2%
                return {
                    "type": "Double Top",
                    "signal": "bearish",
                    "title": "Double Top Pattern",
                    "description": f"Two peaks at similar levels (~${last_two[0][1]:.2f}). Bearish reversal pattern if neckline breaks."
                }

        # Find troughs for double bottom
        troughs = []
        for i in range(3, len(recent_low)-3):
            if recent_low[i] < min(recent_low[i-3:i]) and recent_low[i] < min(recent_low[i+1:i+4]):
                troughs.append((i, recent_low[i]))

        if len(troughs) >= 2:
            last_two = troughs[-2:]
            if abs(last_two[0][1] - last_two[1][1]) / last_two[0][1] < 0.02:  # Within 2%
                return {
                    "type": "Double Bottom",
                    "signal": "bullish",
                    "title": "Double Bottom Pattern",
                    "description": f"Two troughs at similar levels (~${last_two[0][1]:.2f}). Bullish reversal pattern if neckline breaks."
                }

        return None
