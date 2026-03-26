from sqlalchemy import Column, Integer, String, DateTime, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Stock(Base):
    __tablename__ = "stocks"

    id = Column(Integer, primary_key=True, index=True)
    symbol = Column(String(10), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False)
    sector = Column(String(50), default="Retail")
    current_price = Column(Float, nullable=True)
    previous_close = Column(Float, nullable=True)
    volume = Column(Integer, nullable=True)
    avg_volume = Column(Integer, nullable=True)
    market_cap = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    news_items = relationship("NewsItem", back_populates="stock")
    broker_recommendations = relationship("BrokerRecommendation", back_populates="stock")
    opportunities = relationship("InvestmentOpportunity", back_populates="stock")
