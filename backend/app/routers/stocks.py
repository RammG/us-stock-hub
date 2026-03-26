from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from app.database import get_db
from app.models import Stock
from app.schemas import StockResponse
from app.services import StockDataService, BrokerRatingsService
from app.services.chart_analyzer import ChartAnalyzer
from app.config import settings

router = APIRouter(prefix="/api/stocks", tags=["stocks"])

stock_service = StockDataService()
broker_service = BrokerRatingsService()
chart_analyzer = ChartAnalyzer()


@router.get("/market-overview")
async def get_market_overview():
    """Get major market indices (S&P 500, NASDAQ, DOW, VIX)."""
    indices = ["^GSPC", "^IXIC", "^DJI", "^VIX"]
    index_names = {
        "^GSPC": "S&P 500",
        "^IXIC": "NASDAQ",
        "^DJI": "DOW",
        "^VIX": "VIX"
    }

    result = []
    for symbol in indices:
        data = await stock_service.get_stock_info(symbol)
        if data:
            result.append({
                "symbol": symbol,
                "name": index_names.get(symbol, symbol),
                "current_price": data.get("current_price"),
                "price_change": data.get("price_change"),
                "price_change_pct": data.get("price_change_pct"),
            })

    return result


@router.get("", response_model=List[dict])
async def get_all_stocks(db: AsyncSession = Depends(get_db)):
    """Get all tracked retail stocks with current data."""
    stocks_data = await stock_service.get_multiple_stocks(settings.tracked_symbols)

    result = []
    for symbol in settings.tracked_symbols:
        if symbol in stocks_data:
            data = stocks_data[symbol]
            result.append(data)

    return result


@router.get("/ai", response_model=List[dict])
async def get_ai_stocks(db: AsyncSession = Depends(get_db)):
    """Get all tracked AI stocks and ETFs with current data."""
    stocks_data = await stock_service.get_multiple_stocks(settings.ai_symbols)

    result = []
    for symbol in settings.ai_symbols:
        if symbol in stocks_data:
            data = stocks_data[symbol]
            result.append(data)

    return result


@router.get("/{symbol}")
async def get_stock(symbol: str, db: AsyncSession = Depends(get_db)):
    """Get detailed stock information."""
    symbol = symbol.upper()

    if symbol not in settings.tracked_symbols:
        raise HTTPException(status_code=404, detail=f"Stock {symbol} not in tracked list")

    stock_data = await stock_service.get_stock_info(symbol)

    if not stock_data:
        raise HTTPException(status_code=404, detail=f"Could not fetch data for {symbol}")

    return stock_data


@router.get("/{symbol}/history")
async def get_stock_history(
    symbol: str,
    period: str = "1mo",
    interval: str = "1d",
    db: AsyncSession = Depends(get_db)
):
    """Get historical price data for a stock."""
    symbol = symbol.upper()

    history = await stock_service.get_historical_data(symbol, period, interval)

    if not history:
        raise HTTPException(status_code=404, detail=f"Could not fetch history for {symbol}")

    return {"symbol": symbol, "period": period, "interval": interval, "data": history}


@router.get("/{symbol}/premarket")
async def get_premarket(symbol: str, db: AsyncSession = Depends(get_db)):
    """Get pre-market data for a stock."""
    symbol = symbol.upper()

    premarket_data = await stock_service.get_premarket_data(symbol)

    if not premarket_data:
        return {"symbol": symbol, "message": "No pre-market data available"}

    return premarket_data


@router.get("/{symbol}/broker-ratings")
async def get_broker_ratings(symbol: str, db: AsyncSession = Depends(get_db)):
    """Get broker recommendations for a stock."""
    symbol = symbol.upper()

    recommendations = await broker_service.get_recommendations(symbol)
    analyst_info = await broker_service.get_analyst_info(symbol)

    return {
        "symbol": symbol,
        "analyst_summary": analyst_info,
        "recommendations": recommendations,
    }


@router.get("/{symbol}/earnings")
async def get_earnings(symbol: str, db: AsyncSession = Depends(get_db)):
    """Get earnings information for a stock."""
    symbol = symbol.upper()

    earnings_info = await broker_service.get_earnings_info(symbol)

    if not earnings_info:
        raise HTTPException(status_code=404, detail=f"Could not fetch earnings for {symbol}")

    return earnings_info


@router.get("/calendar/earnings")
async def get_earnings_calendar():
    """Get upcoming earnings dates for all tracked stocks."""
    import asyncio
    from datetime import datetime

    all_symbols = settings.tracked_symbols + settings.ai_symbols
    # Remove duplicates
    all_symbols = list(set(all_symbols))

    tasks = [broker_service.get_earnings_info(symbol) for symbol in all_symbols]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    earnings = []
    for symbol, result in zip(all_symbols, results):
        if isinstance(result, dict) and result.get("next_earnings_date"):
            earnings_date = result["next_earnings_date"]
            # Convert to string if it's a date object
            if hasattr(earnings_date, 'isoformat'):
                earnings_date = earnings_date.isoformat()
            elif hasattr(earnings_date, 'strftime'):
                earnings_date = earnings_date.strftime("%Y-%m-%d")

            earnings.append({
                "symbol": symbol,
                "earnings_date": earnings_date,
                "trailing_eps": result.get("trailing_eps"),
                "forward_eps": result.get("forward_eps"),
            })

    # Sort by earnings date
    earnings.sort(key=lambda x: x["earnings_date"] if x["earnings_date"] else "9999-99-99")

    return {"earnings": earnings}


@router.get("/{symbol}/analysis")
async def get_chart_analysis(symbol: str):
    """Get technical analysis for a stock chart."""
    symbol = symbol.upper()

    analysis = await chart_analyzer.analyze(symbol)

    if analysis.get("error"):
        raise HTTPException(status_code=404, detail=analysis["error"])

    return analysis
