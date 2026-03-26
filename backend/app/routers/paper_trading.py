from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional
from app.database import get_db
from app.services.paper_trading import PaperTradingService

router = APIRouter(prefix="/api/paper-trading", tags=["paper-trading"])

paper_trading_service = PaperTradingService()


class StockTradeRequest(BaseModel):
    symbol: str
    quantity: int
    price: Optional[float] = None
    notes: Optional[str] = None


class OptionTradeRequest(BaseModel):
    symbol: str
    option_type: str  # "call" or "put"
    strike_price: float
    expiry_date: str  # YYYY-MM-DD
    contracts: int
    premium: float
    notes: Optional[str] = None


@router.get("/portfolio")
async def get_portfolio(db: AsyncSession = Depends(get_db)):
    """Get portfolio summary with all positions."""
    try:
        summary = await paper_trading_service.get_portfolio_summary(db)
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/buy/stock")
async def buy_stock(request: StockTradeRequest, db: AsyncSession = Depends(get_db)):
    """Buy stock shares."""
    try:
        result = await paper_trading_service.buy_stock(
            db,
            symbol=request.symbol,
            quantity=request.quantity,
            price=request.price,
            notes=request.notes,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sell/stock")
async def sell_stock(request: StockTradeRequest, db: AsyncSession = Depends(get_db)):
    """Sell stock shares."""
    try:
        result = await paper_trading_service.sell_stock(
            db,
            symbol=request.symbol,
            quantity=request.quantity,
            price=request.price,
            notes=request.notes,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/buy/option")
async def buy_option(request: OptionTradeRequest, db: AsyncSession = Depends(get_db)):
    """Buy option contracts."""
    if request.option_type not in ["call", "put"]:
        raise HTTPException(status_code=400, detail="option_type must be 'call' or 'put'")

    try:
        result = await paper_trading_service.buy_option(
            db,
            symbol=request.symbol,
            option_type=request.option_type,
            strike_price=request.strike_price,
            expiry_date=request.expiry_date,
            contracts=request.contracts,
            premium=request.premium,
            notes=request.notes,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/sell/option")
async def sell_option(request: OptionTradeRequest, db: AsyncSession = Depends(get_db)):
    """Sell/close option contracts."""
    if request.option_type not in ["call", "put"]:
        raise HTTPException(status_code=400, detail="option_type must be 'call' or 'put'")

    try:
        result = await paper_trading_service.sell_option(
            db,
            symbol=request.symbol,
            option_type=request.option_type,
            strike_price=request.strike_price,
            expiry_date=request.expiry_date,
            contracts=request.contracts,
            premium=request.premium,
            notes=request.notes,
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trades")
async def get_trades(limit: int = 50, db: AsyncSession = Depends(get_db)):
    """Get trade history."""
    try:
        trades = await paper_trading_service.get_trade_history(db, limit)
        return {"total": len(trades), "trades": trades}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/performance")
async def get_performance(days: int = 30, db: AsyncSession = Depends(get_db)):
    """Get daily performance data."""
    try:
        performance = await paper_trading_service.get_daily_performance(db, days)
        return {"days": len(performance), "data": performance}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reset")
async def reset_portfolio(db: AsyncSession = Depends(get_db)):
    """Reset portfolio to initial $10K."""
    try:
        result = await paper_trading_service.reset_portfolio(db)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
