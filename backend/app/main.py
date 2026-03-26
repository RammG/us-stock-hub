from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import pytz

from app.database import init_db
from app.routers import news_router, stocks_router, investments_router
from app.routers.paper_trading import router as paper_trading_router
from app.config import settings
from app.services import StockDataService


# Scheduler for auto-refresh
scheduler = AsyncIOScheduler()
stock_service = StockDataService()


async def refresh_stock_data():
    """Background task to refresh stock data during market hours."""
    eastern = pytz.timezone("US/Eastern")
    now = datetime.now(eastern)

    # Check if within market hours (9:30 AM - 4:00 PM ET, weekdays)
    if now.weekday() >= 5:  # Saturday or Sunday
        return

    market_open = now.replace(
        hour=settings.market_open_hour,
        minute=settings.market_open_minute,
        second=0,
        microsecond=0,
    )
    market_close = now.replace(
        hour=settings.market_close_hour,
        minute=settings.market_close_minute,
        second=0,
        microsecond=0,
    )

    # Also refresh during pre-market (4 AM - 9:30 AM)
    premarket_open = now.replace(hour=4, minute=0, second=0, microsecond=0)

    if premarket_open <= now <= market_close:
        print(f"[{now}] Refreshing stock data...")
        await stock_service.get_multiple_stocks(settings.tracked_symbols)
        print(f"[{now}] Stock data refreshed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    print("Database initialized")

    # Start scheduler
    scheduler.add_job(
        refresh_stock_data,
        trigger=IntervalTrigger(seconds=settings.refresh_interval),
        id="refresh_stocks",
        name="Refresh stock data",
        replace_existing=True,
    )
    scheduler.start()
    print(f"Scheduler started - refreshing every {settings.refresh_interval} seconds")

    yield

    # Shutdown
    scheduler.shutdown()
    print("Scheduler stopped")


app = FastAPI(
    title=settings.app_name,
    description="Pre-market news and investment opportunity tracker for US retail stocks",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(news_router)
app.include_router(stocks_router)
app.include_router(investments_router)
app.include_router(paper_trading_router)


@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "version": "1.0.0",
        "status": "running",
        "tracked_symbols": settings.tracked_symbols,
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}


@app.get("/api/config")
async def get_config():
    """Get current configuration."""
    return {
        "tracked_symbols": settings.tracked_symbols,
        "refresh_interval": settings.refresh_interval,
        "thresholds": {
            "volume_spike": settings.volume_spike_threshold,
            "price_gap": settings.price_gap_threshold,
            "earnings_surprise": settings.earnings_surprise_threshold,
        },
        "market_hours": {
            "open": f"{settings.market_open_hour}:{settings.market_open_minute:02d}",
            "close": f"{settings.market_close_hour}:{settings.market_close_minute:02d}",
        },
    }
