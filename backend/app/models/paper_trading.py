from sqlalchemy import Column, Integer, Float, String, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.database import Base


class TradeType(str, enum.Enum):
    BUY = "buy"
    SELL = "sell"


class PositionType(str, enum.Enum):
    STOCK = "stock"
    CALL = "call"
    PUT = "put"


class PaperPortfolio(Base):
    """Paper trading portfolio with cash balance."""
    __tablename__ = "paper_portfolios"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), default="Default Portfolio")
    initial_balance = Column(Float, default=10000.0)
    cash_balance = Column(Float, default=10000.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    positions = relationship("PaperPosition", back_populates="portfolio")
    trades = relationship("PaperTrade", back_populates="portfolio")


class PaperPosition(Base):
    """Current stock or option positions."""
    __tablename__ = "paper_positions"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("paper_portfolios.id"), nullable=False)
    symbol = Column(String(10), nullable=False)
    position_type = Column(String(10), default="stock")  # stock, call, put
    quantity = Column(Integer, default=0)
    avg_cost = Column(Float, default=0.0)

    # For options only
    strike_price = Column(Float, nullable=True)
    expiry_date = Column(String(10), nullable=True)  # YYYY-MM-DD

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    portfolio = relationship("PaperPortfolio", back_populates="positions")


class PaperTrade(Base):
    """Trade history for paper trading."""
    __tablename__ = "paper_trades"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("paper_portfolios.id"), nullable=False)
    symbol = Column(String(10), nullable=False)
    trade_type = Column(String(10), nullable=False)  # buy, sell
    position_type = Column(String(10), default="stock")  # stock, call, put
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)

    # For options
    strike_price = Column(Float, nullable=True)
    expiry_date = Column(String(10), nullable=True)

    # P&L for closing trades
    realized_pnl = Column(Float, nullable=True)

    notes = Column(String(500), nullable=True)
    trade_date = Column(DateTime, default=datetime.utcnow)

    # Relationships
    portfolio = relationship("PaperPortfolio", back_populates="trades")


class DailySnapshot(Base):
    """Daily portfolio value snapshots for performance tracking."""
    __tablename__ = "daily_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    portfolio_id = Column(Integer, ForeignKey("paper_portfolios.id"), nullable=False)
    date = Column(String(10), nullable=False)  # YYYY-MM-DD
    cash_balance = Column(Float, nullable=False)
    positions_value = Column(Float, nullable=False)
    total_value = Column(Float, nullable=False)
    daily_pnl = Column(Float, default=0.0)
    daily_pnl_pct = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
