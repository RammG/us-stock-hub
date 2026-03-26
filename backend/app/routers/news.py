from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.database import get_db
from app.services import NewsFetcher, BlackSwanDetector, NewsPriceCorrelator
from app.config import settings

router = APIRouter(prefix="/api/news", tags=["news"])

news_fetcher = NewsFetcher()
black_swan_detector = BlackSwanDetector()
news_price_correlator = NewsPriceCorrelator()


@router.get("/premarket")
async def get_premarket_news(
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Get pre-market news summary for all tracked stocks."""
    news = await news_fetcher.get_premarket_news(
        settings.tracked_symbols,
        limit_per_symbol=5
    )

    return {
        "total": len(news),
        "symbols": settings.tracked_symbols,
        "news": news[:limit],
    }


@router.get("/stock/{symbol}")
async def get_stock_news(
    symbol: str,
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """Get news for a specific stock."""
    symbol = symbol.upper()

    news = await news_fetcher.get_stock_news(symbol, limit)

    return {
        "symbol": symbol,
        "total": len(news),
        "news": news,
    }


@router.get("/stock/{symbol}/correlated")
async def get_correlated_stock_news(
    symbol: str,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Get news for a specific stock with price movement correlation."""
    symbol = symbol.upper()

    correlated_news = await news_price_correlator.get_correlated_news(symbol, limit)

    return {
        "symbol": symbol,
        "total": len(correlated_news),
        "news": correlated_news,
    }


@router.get("/search")
async def search_news(
    query: str,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """Search news by keyword."""
    news = await news_fetcher.search_news(query, limit)

    return {
        "query": query,
        "total": len(news),
        "news": news,
    }


@router.get("/black-swan")
async def get_black_swan_events(db: AsyncSession = Depends(get_db)):
    """Detect and return black swan events across all tracked stocks."""
    events = await black_swan_detector.scan_all_symbols(settings.tracked_symbols)

    return {
        "total": len(events),
        "symbols_scanned": settings.tracked_symbols,
        "thresholds": {
            "volume_spike": f"{settings.volume_spike_threshold}x average",
            "price_gap": f"{settings.price_gap_threshold * 100}%",
        },
        "events": events,
    }


@router.get("/black-swan/{symbol}")
async def get_stock_black_swan(
    symbol: str,
    db: AsyncSession = Depends(get_db)
):
    """Check for black swan events for a specific stock."""
    symbol = symbol.upper()

    events = []

    volume_event = await black_swan_detector.detect_volume_spike(symbol)
    if volume_event:
        events.append(volume_event)

    price_event = await black_swan_detector.detect_price_gap(symbol)
    if price_event:
        events.append(price_event)

    premarket_event = await black_swan_detector.detect_premarket_movement(symbol)
    if premarket_event:
        events.append(premarket_event)

    return {
        "symbol": symbol,
        "total": len(events),
        "events": events,
    }
