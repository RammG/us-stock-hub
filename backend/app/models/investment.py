from sqlalchemy import Column, Integer, String, DateTime, Float, Date, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class BrokerRecommendation(Base):
    __tablename__ = "broker_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    firm = Column(String(100), nullable=False)
    rating = Column(String(20), nullable=False)  # Buy, Hold, Sell, Strong Buy, etc.
    target_price = Column(Float, nullable=True)
    previous_rating = Column(String(20), nullable=True)
    previous_target = Column(Float, nullable=True)
    date = Column(Date, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="broker_recommendations")


class InvestmentOpportunity(Base):
    __tablename__ = "investment_opportunities"

    id = Column(Integer, primary_key=True, index=True)
    stock_id = Column(Integer, ForeignKey("stocks.id"), nullable=False)
    opportunity_type = Column(String(50), nullable=False)  # black_swan, broker_upgrade, etc.
    description = Column(Text, nullable=True)
    entry_price = Column(Float, nullable=True)
    target_price = Column(Float, nullable=True)
    stop_loss = Column(Float, nullable=True)
    score = Column(Float, nullable=True)  # Opportunity score 0-100
    status = Column(String(20), default="open")  # open, tracking, closed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    stock = relationship("Stock", back_populates="opportunities")
    tracking = relationship("InvestmentTracking", back_populates="opportunity")


class InvestmentTracking(Base):
    __tablename__ = "investment_tracking"

    id = Column(Integer, primary_key=True, index=True)
    opportunity_id = Column(Integer, ForeignKey("investment_opportunities.id"), nullable=False)
    entry_date = Column(Date, nullable=False)
    entry_price = Column(Float, nullable=False)
    exit_date = Column(Date, nullable=True)
    exit_price = Column(Float, nullable=True)
    shares = Column(Integer, nullable=False)
    realized_pnl = Column(Float, nullable=True)
    status = Column(String(20), default="active")  # active, closed
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    opportunity = relationship("InvestmentOpportunity", back_populates="tracking")
    snapshots = relationship("PerformanceSnapshot", back_populates="investment")


class PerformanceSnapshot(Base):
    __tablename__ = "performance_snapshots"

    id = Column(Integer, primary_key=True, index=True)
    investment_id = Column(Integer, ForeignKey("investment_tracking.id"), nullable=False)
    date = Column(Date, nullable=False)
    price = Column(Float, nullable=False)
    unrealized_pnl = Column(Float, nullable=False)
    pnl_percentage = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    investment = relationship("InvestmentTracking", back_populates="snapshots")
