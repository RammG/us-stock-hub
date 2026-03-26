import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';
import type { PaperPosition, PaperTrade } from '../types';
import './PortfolioAnalytics.css';

interface Props {
  positions: PaperPosition[];
  trades: PaperTrade[];
  totalValue: number;
  initialBalance: number;
}

const COLORS = ['#2563eb', '#16a34a', '#dc2626', '#eab308', '#8b5cf6', '#ec4899', '#06b6d4', '#f97316'];

export default function PortfolioAnalytics({ positions, trades, totalValue, initialBalance }: Props) {
  // Calculate allocation by position type
  const allocationData = positions.reduce((acc, pos) => {
    const type = pos.position_type === 'stock' ? 'Stocks' : 'Options';
    const existing = acc.find((a) => a.name === type);
    if (existing) {
      existing.value += pos.market_value;
    } else {
      acc.push({ name: type, value: pos.market_value });
    }
    return acc;
  }, [] as { name: string; value: number }[]);

  // Calculate symbol allocation
  const symbolAllocation = positions
    .map((pos) => ({
      name: pos.symbol,
      value: pos.market_value,
    }))
    .sort((a, b) => b.value - a.value)
    .slice(0, 6);

  // Calculate win rate from closed trades
  const closedTrades = trades.filter((t) => t.realized_pnl !== null);
  const winningTrades = closedTrades.filter((t) => (t.realized_pnl || 0) > 0);
  const losingTrades = closedTrades.filter((t) => (t.realized_pnl || 0) < 0);
  const winRate = closedTrades.length > 0
    ? (winningTrades.length / closedTrades.length) * 100
    : 0;

  // Calculate average win/loss
  const avgWin = winningTrades.length > 0
    ? winningTrades.reduce((sum, t) => sum + (t.realized_pnl || 0), 0) / winningTrades.length
    : 0;
  const avgLoss = losingTrades.length > 0
    ? Math.abs(losingTrades.reduce((sum, t) => sum + (t.realized_pnl || 0), 0) / losingTrades.length)
    : 0;

  // Calculate total return
  const totalReturn = ((totalValue - initialBalance) / initialBalance) * 100;

  // Calculate profit factor
  const totalWins = winningTrades.reduce((sum, t) => sum + (t.realized_pnl || 0), 0);
  const totalLosses = Math.abs(losingTrades.reduce((sum, t) => sum + (t.realized_pnl || 0), 0));
  const profitFactor = totalLosses > 0 ? totalWins / totalLosses : totalWins > 0 ? Infinity : 0;

  return (
    <div className="portfolio-analytics">
      <div className="analytics-grid">
        {/* Stats Cards */}
        <div className="analytics-card stats-card">
          <h3>Trading Statistics</h3>
          <div className="stats-grid">
            <div className="stat">
              <span className="stat-label">Total Trades</span>
              <span className="stat-value">{trades.length}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Closed Trades</span>
              <span className="stat-value">{closedTrades.length}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Win Rate</span>
              <span className={`stat-value ${winRate >= 50 ? 'positive' : 'negative'}`}>
                {winRate.toFixed(1)}%
              </span>
            </div>
            <div className="stat">
              <span className="stat-label">Profit Factor</span>
              <span className={`stat-value ${profitFactor >= 1 ? 'positive' : 'negative'}`}>
                {profitFactor === Infinity ? '∞' : profitFactor.toFixed(2)}
              </span>
            </div>
            <div className="stat">
              <span className="stat-label">Avg Win</span>
              <span className="stat-value positive">${avgWin.toFixed(2)}</span>
            </div>
            <div className="stat">
              <span className="stat-label">Avg Loss</span>
              <span className="stat-value negative">-${avgLoss.toFixed(2)}</span>
            </div>
          </div>
        </div>

        {/* Total Return */}
        <div className="analytics-card return-card">
          <h3>Total Return</h3>
          <div className={`return-value ${totalReturn >= 0 ? 'positive' : 'negative'}`}>
            {totalReturn >= 0 ? '+' : ''}{totalReturn.toFixed(2)}%
          </div>
          <div className="return-detail">
            ${(totalValue - initialBalance).toFixed(2)} from ${initialBalance.toLocaleString()}
          </div>
        </div>

        {/* Position Type Allocation */}
        {allocationData.length > 0 && (
          <div className="analytics-card chart-card">
            <h3>Position Type</h3>
            <ResponsiveContainer width="100%" height={150}>
              <PieChart>
                <Pie
                  data={allocationData}
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={60}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {allocationData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(value: number) => [`$${value.toFixed(2)}`, 'Value']}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}

        {/* Symbol Allocation */}
        {symbolAllocation.length > 0 && (
          <div className="analytics-card chart-card">
            <h3>Top Holdings</h3>
            <ResponsiveContainer width="100%" height={150}>
              <PieChart>
                <Pie
                  data={symbolAllocation}
                  cx="50%"
                  cy="50%"
                  innerRadius={40}
                  outerRadius={60}
                  paddingAngle={2}
                  dataKey="value"
                >
                  {symbolAllocation.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip
                  formatter={(value: number) => [`$${value.toFixed(2)}`, 'Value']}
                />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </div>
  );
}
