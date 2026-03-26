from typing import List, Optional, Dict
from datetime import datetime, date
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from app.models.paper_trading import PaperPortfolio, PaperPosition, PaperTrade, DailySnapshot
from app.services.stock_data import StockDataService


class PaperTradingService:
    """Service for paper trading operations."""

    INITIAL_BALANCE = 10000.0
    OPTION_MULTIPLIER = 100  # Each option contract = 100 shares

    def __init__(self):
        self.stock_service = StockDataService()

    async def get_or_create_portfolio(self, db: AsyncSession) -> PaperPortfolio:
        """Get existing portfolio or create a new one."""
        result = await db.execute(select(PaperPortfolio).limit(1))
        portfolio = result.scalar_one_or_none()

        if not portfolio:
            portfolio = PaperPortfolio(
                name="Paper Trading Portfolio",
                initial_balance=self.INITIAL_BALANCE,
                cash_balance=self.INITIAL_BALANCE,
            )
            db.add(portfolio)
            await db.commit()
            await db.refresh(portfolio)

        return portfolio

    async def get_portfolio_summary(self, db: AsyncSession) -> dict:
        """Get complete portfolio summary with current values."""
        portfolio = await self.get_or_create_portfolio(db)

        # Get all positions
        result = await db.execute(
            select(PaperPosition).where(
                and_(
                    PaperPosition.portfolio_id == portfolio.id,
                    PaperPosition.quantity > 0
                )
            )
        )
        positions = result.scalars().all()

        # Calculate positions value
        positions_data = []
        total_positions_value = 0.0
        total_unrealized_pnl = 0.0

        for pos in positions:
            current_price = await self._get_current_price(pos.symbol)
            if current_price is None:
                current_price = pos.avg_cost

            if pos.position_type == "stock":
                market_value = current_price * pos.quantity
                cost_basis = pos.avg_cost * pos.quantity
            else:
                # Options - multiply by 100
                market_value = current_price * pos.quantity * self.OPTION_MULTIPLIER
                cost_basis = pos.avg_cost * pos.quantity * self.OPTION_MULTIPLIER

            unrealized_pnl = market_value - cost_basis
            pnl_pct = (unrealized_pnl / cost_basis * 100) if cost_basis > 0 else 0

            total_positions_value += market_value
            total_unrealized_pnl += unrealized_pnl

            positions_data.append({
                "id": pos.id,
                "symbol": pos.symbol,
                "position_type": pos.position_type,
                "quantity": pos.quantity,
                "avg_cost": round(pos.avg_cost, 2),
                "current_price": round(current_price, 2),
                "market_value": round(market_value, 2),
                "cost_basis": round(cost_basis, 2),
                "unrealized_pnl": round(unrealized_pnl, 2),
                "pnl_pct": round(pnl_pct, 2),
                "strike_price": pos.strike_price,
                "expiry_date": pos.expiry_date,
            })

        # Get realized P&L from closed trades
        trades_result = await db.execute(
            select(PaperTrade).where(
                and_(
                    PaperTrade.portfolio_id == portfolio.id,
                    PaperTrade.realized_pnl.isnot(None)
                )
            )
        )
        trades = trades_result.scalars().all()
        total_realized_pnl = sum(t.realized_pnl for t in trades if t.realized_pnl)

        total_value = portfolio.cash_balance + total_positions_value
        total_pnl = total_value - portfolio.initial_balance
        total_pnl_pct = (total_pnl / portfolio.initial_balance * 100)

        return {
            "portfolio_id": portfolio.id,
            "initial_balance": portfolio.initial_balance,
            "cash_balance": round(portfolio.cash_balance, 2),
            "positions_value": round(total_positions_value, 2),
            "total_value": round(total_value, 2),
            "total_pnl": round(total_pnl, 2),
            "total_pnl_pct": round(total_pnl_pct, 2),
            "realized_pnl": round(total_realized_pnl, 2),
            "unrealized_pnl": round(total_unrealized_pnl, 2),
            "positions": positions_data,
            "positions_count": len(positions_data),
        }

    async def buy_stock(
        self,
        db: AsyncSession,
        symbol: str,
        quantity: int,
        price: Optional[float] = None,
        notes: Optional[str] = None
    ) -> dict:
        """Buy stock shares."""
        portfolio = await self.get_or_create_portfolio(db)

        # Get current price if not provided
        if price is None:
            price = await self._get_current_price(symbol)
            if price is None:
                raise ValueError(f"Could not get price for {symbol}")

        total_cost = price * quantity

        # Check if enough cash
        if total_cost > portfolio.cash_balance:
            raise ValueError(f"Insufficient funds. Need ${total_cost:.2f}, have ${portfolio.cash_balance:.2f}")

        # Update cash balance
        portfolio.cash_balance -= total_cost

        # Update or create position
        position = await self._get_position(db, portfolio.id, symbol, "stock")
        if position:
            # Update average cost
            total_shares = position.quantity + quantity
            total_cost_basis = (position.avg_cost * position.quantity) + (price * quantity)
            position.avg_cost = total_cost_basis / total_shares
            position.quantity = total_shares
        else:
            position = PaperPosition(
                portfolio_id=portfolio.id,
                symbol=symbol.upper(),
                position_type="stock",
                quantity=quantity,
                avg_cost=price,
            )
            db.add(position)

        # Record trade
        trade = PaperTrade(
            portfolio_id=portfolio.id,
            symbol=symbol.upper(),
            trade_type="buy",
            position_type="stock",
            quantity=quantity,
            price=price,
            total_amount=total_cost,
            notes=notes,
        )
        db.add(trade)

        await db.commit()

        return {
            "message": f"Bought {quantity} shares of {symbol} at ${price:.2f}",
            "trade_id": trade.id,
            "total_cost": round(total_cost, 2),
            "cash_remaining": round(portfolio.cash_balance, 2),
        }

    async def sell_stock(
        self,
        db: AsyncSession,
        symbol: str,
        quantity: int,
        price: Optional[float] = None,
        notes: Optional[str] = None
    ) -> dict:
        """Sell stock shares."""
        portfolio = await self.get_or_create_portfolio(db)

        # Get position
        position = await self._get_position(db, portfolio.id, symbol, "stock")
        if not position or position.quantity < quantity:
            available = position.quantity if position else 0
            raise ValueError(f"Insufficient shares. Have {available}, trying to sell {quantity}")

        # Get current price if not provided
        if price is None:
            price = await self._get_current_price(symbol)
            if price is None:
                raise ValueError(f"Could not get price for {symbol}")

        total_proceeds = price * quantity
        cost_basis = position.avg_cost * quantity
        realized_pnl = total_proceeds - cost_basis

        # Update cash balance
        portfolio.cash_balance += total_proceeds

        # Update position
        position.quantity -= quantity
        if position.quantity == 0:
            await db.delete(position)

        # Record trade
        trade = PaperTrade(
            portfolio_id=portfolio.id,
            symbol=symbol.upper(),
            trade_type="sell",
            position_type="stock",
            quantity=quantity,
            price=price,
            total_amount=total_proceeds,
            realized_pnl=realized_pnl,
            notes=notes,
        )
        db.add(trade)

        await db.commit()

        return {
            "message": f"Sold {quantity} shares of {symbol} at ${price:.2f}",
            "trade_id": trade.id,
            "total_proceeds": round(total_proceeds, 2),
            "realized_pnl": round(realized_pnl, 2),
            "cash_balance": round(portfolio.cash_balance, 2),
        }

    async def buy_option(
        self,
        db: AsyncSession,
        symbol: str,
        option_type: str,  # "call" or "put"
        strike_price: float,
        expiry_date: str,
        contracts: int,
        premium: float,
        notes: Optional[str] = None
    ) -> dict:
        """Buy option contracts."""
        portfolio = await self.get_or_create_portfolio(db)

        total_cost = premium * contracts * self.OPTION_MULTIPLIER

        # Check if enough cash
        if total_cost > portfolio.cash_balance:
            raise ValueError(f"Insufficient funds. Need ${total_cost:.2f}, have ${portfolio.cash_balance:.2f}")

        # Update cash balance
        portfolio.cash_balance -= total_cost

        # Create position key for options
        option_key = f"{symbol}_{option_type}_{strike_price}_{expiry_date}"

        # Check for existing position
        result = await db.execute(
            select(PaperPosition).where(
                and_(
                    PaperPosition.portfolio_id == portfolio.id,
                    PaperPosition.symbol == symbol.upper(),
                    PaperPosition.position_type == option_type,
                    PaperPosition.strike_price == strike_price,
                    PaperPosition.expiry_date == expiry_date,
                )
            )
        )
        position = result.scalar_one_or_none()

        if position:
            total_contracts = position.quantity + contracts
            total_cost_basis = (position.avg_cost * position.quantity) + (premium * contracts)
            position.avg_cost = total_cost_basis / total_contracts
            position.quantity = total_contracts
        else:
            position = PaperPosition(
                portfolio_id=portfolio.id,
                symbol=symbol.upper(),
                position_type=option_type,
                quantity=contracts,
                avg_cost=premium,
                strike_price=strike_price,
                expiry_date=expiry_date,
            )
            db.add(position)

        # Record trade
        trade = PaperTrade(
            portfolio_id=portfolio.id,
            symbol=symbol.upper(),
            trade_type="buy",
            position_type=option_type,
            quantity=contracts,
            price=premium,
            total_amount=total_cost,
            strike_price=strike_price,
            expiry_date=expiry_date,
            notes=notes,
        )
        db.add(trade)

        await db.commit()

        return {
            "message": f"Bought {contracts} {symbol} {strike_price} {option_type} {expiry_date} at ${premium:.2f}",
            "trade_id": trade.id,
            "total_cost": round(total_cost, 2),
            "cash_remaining": round(portfolio.cash_balance, 2),
        }

    async def sell_option(
        self,
        db: AsyncSession,
        symbol: str,
        option_type: str,
        strike_price: float,
        expiry_date: str,
        contracts: int,
        premium: float,
        notes: Optional[str] = None
    ) -> dict:
        """Sell/close option contracts."""
        portfolio = await self.get_or_create_portfolio(db)

        # Get position
        result = await db.execute(
            select(PaperPosition).where(
                and_(
                    PaperPosition.portfolio_id == portfolio.id,
                    PaperPosition.symbol == symbol.upper(),
                    PaperPosition.position_type == option_type,
                    PaperPosition.strike_price == strike_price,
                    PaperPosition.expiry_date == expiry_date,
                )
            )
        )
        position = result.scalar_one_or_none()

        if not position or position.quantity < contracts:
            available = position.quantity if position else 0
            raise ValueError(f"Insufficient contracts. Have {available}, trying to sell {contracts}")

        total_proceeds = premium * contracts * self.OPTION_MULTIPLIER
        cost_basis = position.avg_cost * contracts * self.OPTION_MULTIPLIER
        realized_pnl = total_proceeds - cost_basis

        # Update cash balance
        portfolio.cash_balance += total_proceeds

        # Update position
        position.quantity -= contracts
        if position.quantity == 0:
            await db.delete(position)

        # Record trade
        trade = PaperTrade(
            portfolio_id=portfolio.id,
            symbol=symbol.upper(),
            trade_type="sell",
            position_type=option_type,
            quantity=contracts,
            price=premium,
            total_amount=total_proceeds,
            strike_price=strike_price,
            expiry_date=expiry_date,
            realized_pnl=realized_pnl,
            notes=notes,
        )
        db.add(trade)

        await db.commit()

        return {
            "message": f"Sold {contracts} {symbol} {strike_price} {option_type} at ${premium:.2f}",
            "trade_id": trade.id,
            "total_proceeds": round(total_proceeds, 2),
            "realized_pnl": round(realized_pnl, 2),
            "cash_balance": round(portfolio.cash_balance, 2),
        }

    async def get_trade_history(
        self,
        db: AsyncSession,
        limit: int = 50
    ) -> List[dict]:
        """Get trade history."""
        portfolio = await self.get_or_create_portfolio(db)

        result = await db.execute(
            select(PaperTrade)
            .where(PaperTrade.portfolio_id == portfolio.id)
            .order_by(PaperTrade.trade_date.desc())
            .limit(limit)
        )
        trades = result.scalars().all()

        return [
            {
                "id": t.id,
                "symbol": t.symbol,
                "trade_type": t.trade_type,
                "position_type": t.position_type,
                "quantity": t.quantity,
                "price": t.price,
                "total_amount": round(t.total_amount, 2),
                "strike_price": t.strike_price,
                "expiry_date": t.expiry_date,
                "realized_pnl": round(t.realized_pnl, 2) if t.realized_pnl else None,
                "notes": t.notes,
                "trade_date": t.trade_date.isoformat(),
            }
            for t in trades
        ]

    async def get_daily_performance(self, db: AsyncSession, days: int = 30) -> List[dict]:
        """Get daily performance snapshots."""
        portfolio = await self.get_or_create_portfolio(db)

        result = await db.execute(
            select(DailySnapshot)
            .where(DailySnapshot.portfolio_id == portfolio.id)
            .order_by(DailySnapshot.date.desc())
            .limit(days)
        )
        snapshots = result.scalars().all()

        return [
            {
                "date": s.date,
                "cash_balance": s.cash_balance,
                "positions_value": s.positions_value,
                "total_value": s.total_value,
                "daily_pnl": s.daily_pnl,
                "daily_pnl_pct": s.daily_pnl_pct,
            }
            for s in reversed(snapshots)
        ]

    async def reset_portfolio(self, db: AsyncSession) -> dict:
        """Reset portfolio to initial state."""
        portfolio = await self.get_or_create_portfolio(db)

        # Delete all positions
        await db.execute(
            PaperPosition.__table__.delete().where(
                PaperPosition.portfolio_id == portfolio.id
            )
        )

        # Delete all trades
        await db.execute(
            PaperTrade.__table__.delete().where(
                PaperTrade.portfolio_id == portfolio.id
            )
        )

        # Delete all snapshots
        await db.execute(
            DailySnapshot.__table__.delete().where(
                DailySnapshot.portfolio_id == portfolio.id
            )
        )

        # Reset cash balance
        portfolio.cash_balance = portfolio.initial_balance

        await db.commit()

        return {
            "message": "Portfolio reset successfully",
            "cash_balance": portfolio.initial_balance,
        }

    async def _get_current_price(self, symbol: str) -> Optional[float]:
        """Get current stock price."""
        stock_data = await self.stock_service.get_stock_info(symbol)
        if stock_data:
            return stock_data.get("current_price")
        return None

    async def _get_position(
        self,
        db: AsyncSession,
        portfolio_id: int,
        symbol: str,
        position_type: str
    ) -> Optional[PaperPosition]:
        """Get existing position."""
        result = await db.execute(
            select(PaperPosition).where(
                and_(
                    PaperPosition.portfolio_id == portfolio_id,
                    PaperPosition.symbol == symbol.upper(),
                    PaperPosition.position_type == position_type,
                )
            )
        )
        return result.scalar_one_or_none()
