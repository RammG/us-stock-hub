from pydantic import BaseModel
from datetime import datetime, date
from typing import Optional, List


# Stock schemas
class StockBase(BaseModel):
    symbol: str
    name: str
    sector: str = "Retail"


class StockCreate(StockBase):
    pass


class StockResponse(StockBase):
    id: int
    current_price: Optional[float] = None
    previous_close: Optional[float] = None
    volume: Optional[int] = None
    avg_volume: Optional[int] = None
    market_cap: Optional[float] = None
    price_change: Optional[float] = None
    price_change_pct: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# News schemas
class NewsItemBase(BaseModel):
    title: str
    summary: Optional[str] = None
    source: Optional[str] = None
    url: Optional[str] = None


class NewsItemResponse(NewsItemBase):
    id: int
    stock_id: Optional[int] = None
    stock_symbol: Optional[str] = None
    published_at: Optional[datetime] = None
    sentiment_score: Optional[float] = None
    is_black_swan: bool = False
    black_swan_type: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


# Broker recommendation schemas
class BrokerRecommendationBase(BaseModel):
    firm: str
    rating: str
    target_price: Optional[float] = None


class BrokerRecommendationResponse(BrokerRecommendationBase):
    id: int
    stock_id: int
    stock_symbol: Optional[str] = None
    previous_rating: Optional[str] = None
    previous_target: Optional[float] = None
    date: date
    created_at: datetime

    class Config:
        from_attributes = True


# Investment opportunity schemas
class InvestmentOpportunityBase(BaseModel):
    opportunity_type: str
    description: Optional[str] = None
    entry_price: Optional[float] = None
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None


class InvestmentOpportunityCreate(InvestmentOpportunityBase):
    stock_id: int


class InvestmentOpportunityResponse(InvestmentOpportunityBase):
    id: int
    stock_id: int
    stock_symbol: Optional[str] = None
    score: Optional[float] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Investment tracking schemas
class InvestmentTrackingBase(BaseModel):
    entry_date: date
    entry_price: float
    shares: int
    notes: Optional[str] = None


class InvestmentTrackingCreate(InvestmentTrackingBase):
    opportunity_id: int


class InvestmentTrackingResponse(InvestmentTrackingBase):
    id: int
    opportunity_id: int
    exit_date: Optional[date] = None
    exit_price: Optional[float] = None
    realized_pnl: Optional[float] = None
    unrealized_pnl: Optional[float] = None
    pnl_percentage: Optional[float] = None
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Performance snapshot schemas
class PerformanceSnapshotResponse(BaseModel):
    id: int
    investment_id: int
    date: date
    price: float
    unrealized_pnl: float
    pnl_percentage: float
    created_at: datetime

    class Config:
        from_attributes = True


# Portfolio summary
class PortfolioSummary(BaseModel):
    total_invested: float
    total_current_value: float
    total_realized_pnl: float
    total_unrealized_pnl: float
    total_pnl_percentage: float
    active_investments: int
    closed_investments: int
    daily_change: Optional[float] = None
    weekly_change: Optional[float] = None
    monthly_change: Optional[float] = None
