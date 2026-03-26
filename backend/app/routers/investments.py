from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from datetime import date, datetime, timedelta
from app.database import get_db
from app.models import (
    Stock,
    InvestmentOpportunity,
    InvestmentTracking,
    PerformanceSnapshot,
)
from app.schemas import (
    InvestmentOpportunityCreate,
    InvestmentOpportunityResponse,
    InvestmentTrackingCreate,
    InvestmentTrackingResponse,
    PerformanceSnapshotResponse,
    PortfolioSummary,
)
from app.services import StockDataService, BlackSwanDetector, OpportunityScanner
from app.config import settings

router = APIRouter(prefix="/api/investments", tags=["investments"])

stock_service = StockDataService()
black_swan_detector = BlackSwanDetector()
opportunity_scanner = OpportunityScanner()


@router.get("/opportunities")
async def get_opportunities(
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all investment opportunities."""
    query = select(InvestmentOpportunity).order_by(InvestmentOpportunity.created_at.desc())

    if status:
        query = query.where(InvestmentOpportunity.status == status)

    result = await db.execute(query)
    opportunities = result.scalars().all()

    # Enrich with stock symbols
    enriched = []
    for opp in opportunities:
        stock_result = await db.execute(
            select(Stock).where(Stock.id == opp.stock_id)
        )
        stock = stock_result.scalar_one_or_none()

        enriched.append({
            "id": opp.id,
            "stock_id": opp.stock_id,
            "stock_symbol": stock.symbol if stock else None,
            "opportunity_type": opp.opportunity_type,
            "description": opp.description,
            "entry_price": opp.entry_price,
            "target_price": opp.target_price,
            "stop_loss": opp.stop_loss,
            "score": opp.score,
            "status": opp.status,
            "created_at": opp.created_at,
            "updated_at": opp.updated_at,
        })

    return {"total": len(enriched), "opportunities": enriched}


@router.post("/opportunities")
async def create_opportunity(
    opportunity: InvestmentOpportunityCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new investment opportunity."""
    new_opp = InvestmentOpportunity(
        stock_id=opportunity.stock_id,
        opportunity_type=opportunity.opportunity_type,
        description=opportunity.description,
        entry_price=opportunity.entry_price,
        target_price=opportunity.target_price,
        stop_loss=opportunity.stop_loss,
        status="open",
    )

    db.add(new_opp)
    await db.commit()
    await db.refresh(new_opp)

    return {"id": new_opp.id, "message": "Opportunity created successfully"}


@router.put("/opportunities/{opportunity_id}")
async def update_opportunity(
    opportunity_id: int,
    status: str,
    db: AsyncSession = Depends(get_db)
):
    """Update opportunity status."""
    result = await db.execute(
        select(InvestmentOpportunity).where(InvestmentOpportunity.id == opportunity_id)
    )
    opportunity = result.scalar_one_or_none()

    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    opportunity.status = status
    await db.commit()

    return {"id": opportunity_id, "status": status, "message": "Updated successfully"}


@router.get("/opportunities/generate")
async def generate_opportunities(db: AsyncSession = Depends(get_db)):
    """Auto-generate investment opportunities from black swan events."""
    events = await black_swan_detector.scan_all_symbols(settings.tracked_symbols)

    opportunities = []
    for event in events:
        opp = await black_swan_detector.generate_opportunity(event)
        opportunities.append(opp)

    return {
        "total_events": len(events),
        "opportunities": opportunities,
    }


@router.get("/opportunities/scan/short-term")
async def scan_short_term_opportunities(db: AsyncSession = Depends(get_db)):
    """Scan for short-term trading opportunities using technical indicators."""
    # Combine AI and retail symbols for scanning
    all_symbols = settings.ai_symbols + settings.tracked_symbols

    opportunities = await opportunity_scanner.scan_short_term(all_symbols)

    return {
        "timeframe": "short_term",
        "total": len(opportunities),
        "symbols_scanned": len(all_symbols),
        "opportunities": opportunities,
    }


@router.get("/opportunities/scan/long-term")
async def scan_long_term_opportunities(db: AsyncSession = Depends(get_db)):
    """Scan for long-term trading opportunities using technical indicators."""
    # Combine AI and retail symbols for scanning
    all_symbols = settings.ai_symbols + settings.tracked_symbols

    opportunities = await opportunity_scanner.scan_long_term(all_symbols)

    return {
        "timeframe": "long_term",
        "total": len(opportunities),
        "symbols_scanned": len(all_symbols),
        "opportunities": opportunities,
    }


@router.get("")
async def get_investments(
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get all tracked investments."""
    query = select(InvestmentTracking).order_by(InvestmentTracking.entry_date.desc())

    if status:
        query = query.where(InvestmentTracking.status == status)

    result = await db.execute(query)
    investments = result.scalars().all()

    # Enrich with current prices and P&L
    enriched = []
    for inv in investments:
        opp_result = await db.execute(
            select(InvestmentOpportunity).where(InvestmentOpportunity.id == inv.opportunity_id)
        )
        opp = opp_result.scalar_one_or_none()

        stock_symbol = None
        current_price = None
        unrealized_pnl = None
        pnl_percentage = None

        if opp:
            stock_result = await db.execute(
                select(Stock).where(Stock.id == opp.stock_id)
            )
            stock = stock_result.scalar_one_or_none()
            if stock:
                stock_symbol = stock.symbol
                stock_data = await stock_service.get_stock_info(stock.symbol)
                if stock_data:
                    current_price = stock_data.get("current_price")
                    if current_price and inv.status == "active":
                        unrealized_pnl = (current_price - inv.entry_price) * inv.shares
                        pnl_percentage = ((current_price - inv.entry_price) / inv.entry_price) * 100

        enriched.append({
            "id": inv.id,
            "opportunity_id": inv.opportunity_id,
            "stock_symbol": stock_symbol,
            "entry_date": inv.entry_date,
            "entry_price": inv.entry_price,
            "shares": inv.shares,
            "current_price": current_price,
            "exit_date": inv.exit_date,
            "exit_price": inv.exit_price,
            "realized_pnl": inv.realized_pnl,
            "unrealized_pnl": round(unrealized_pnl, 2) if unrealized_pnl else None,
            "pnl_percentage": round(pnl_percentage, 2) if pnl_percentage else None,
            "status": inv.status,
            "notes": inv.notes,
            "created_at": inv.created_at,
        })

    return {"total": len(enriched), "investments": enriched}


@router.post("")
async def create_investment(
    investment: InvestmentTrackingCreate,
    db: AsyncSession = Depends(get_db)
):
    """Track a new investment."""
    # Verify opportunity exists
    result = await db.execute(
        select(InvestmentOpportunity).where(
            InvestmentOpportunity.id == investment.opportunity_id
        )
    )
    opportunity = result.scalar_one_or_none()

    if not opportunity:
        raise HTTPException(status_code=404, detail="Opportunity not found")

    new_inv = InvestmentTracking(
        opportunity_id=investment.opportunity_id,
        entry_date=investment.entry_date,
        entry_price=investment.entry_price,
        shares=investment.shares,
        notes=investment.notes,
        status="active",
    )

    db.add(new_inv)

    # Update opportunity status
    opportunity.status = "tracking"

    await db.commit()
    await db.refresh(new_inv)

    return {"id": new_inv.id, "message": "Investment tracked successfully"}


@router.put("/{investment_id}/close")
async def close_investment(
    investment_id: int,
    exit_price: float,
    db: AsyncSession = Depends(get_db)
):
    """Close an investment position."""
    result = await db.execute(
        select(InvestmentTracking).where(InvestmentTracking.id == investment_id)
    )
    investment = result.scalar_one_or_none()

    if not investment:
        raise HTTPException(status_code=404, detail="Investment not found")

    investment.exit_date = date.today()
    investment.exit_price = exit_price
    investment.realized_pnl = (exit_price - investment.entry_price) * investment.shares
    investment.status = "closed"

    # Update opportunity status
    opp_result = await db.execute(
        select(InvestmentOpportunity).where(
            InvestmentOpportunity.id == investment.opportunity_id
        )
    )
    opportunity = opp_result.scalar_one_or_none()
    if opportunity:
        opportunity.status = "closed"

    await db.commit()

    return {
        "id": investment_id,
        "realized_pnl": investment.realized_pnl,
        "message": "Investment closed successfully",
    }


@router.get("/{investment_id}/performance")
async def get_investment_performance(
    investment_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get performance history for an investment."""
    result = await db.execute(
        select(PerformanceSnapshot)
        .where(PerformanceSnapshot.investment_id == investment_id)
        .order_by(PerformanceSnapshot.date)
    )
    snapshots = result.scalars().all()

    return {
        "investment_id": investment_id,
        "snapshots": [
            {
                "date": s.date,
                "price": s.price,
                "unrealized_pnl": s.unrealized_pnl,
                "pnl_percentage": s.pnl_percentage,
            }
            for s in snapshots
        ],
    }


@router.get("/summary")
async def get_portfolio_summary(db: AsyncSession = Depends(get_db)):
    """Get portfolio summary with daily/weekly/monthly returns."""
    # Get all investments
    result = await db.execute(select(InvestmentTracking))
    investments = result.scalars().all()

    total_invested = 0
    total_current_value = 0
    total_realized_pnl = 0
    total_unrealized_pnl = 0
    active_count = 0
    closed_count = 0

    for inv in investments:
        invested = inv.entry_price * inv.shares
        total_invested += invested

        if inv.status == "active":
            active_count += 1
            # Get current price
            opp_result = await db.execute(
                select(InvestmentOpportunity).where(
                    InvestmentOpportunity.id == inv.opportunity_id
                )
            )
            opp = opp_result.scalar_one_or_none()
            if opp:
                stock_result = await db.execute(
                    select(Stock).where(Stock.id == opp.stock_id)
                )
                stock = stock_result.scalar_one_or_none()
                if stock:
                    stock_data = await stock_service.get_stock_info(stock.symbol)
                    if stock_data and stock_data.get("current_price"):
                        current_value = stock_data["current_price"] * inv.shares
                        total_current_value += current_value
                        total_unrealized_pnl += current_value - invested
        else:
            closed_count += 1
            if inv.realized_pnl:
                total_realized_pnl += inv.realized_pnl

    total_pnl = total_realized_pnl + total_unrealized_pnl
    total_pnl_pct = (total_pnl / total_invested * 100) if total_invested > 0 else 0

    return {
        "total_invested": round(total_invested, 2),
        "total_current_value": round(total_current_value, 2),
        "total_realized_pnl": round(total_realized_pnl, 2),
        "total_unrealized_pnl": round(total_unrealized_pnl, 2),
        "total_pnl_percentage": round(total_pnl_pct, 2),
        "active_investments": active_count,
        "closed_investments": closed_count,
    }
