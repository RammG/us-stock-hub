import { useState, useEffect } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from 'recharts';
import PortfolioAnalytics from '../components/PortfolioAnalytics';
import {
  getPaperPortfolio,
  getPaperTrades,
  getPaperPerformance,
  buyStock,
  sellStock,
  buyOption,
  sellOption,
  resetPaperPortfolio,
} from '../services/api';
import type { PaperPortfolioSummary, PaperTrade, DailyPerformance, PaperPosition } from '../types';
import './Portfolio.css';

type TradeMode = 'buy-stock' | 'sell-stock' | 'buy-option' | 'sell-option';

export default function Portfolio() {
  const [portfolio, setPortfolio] = useState<PaperPortfolioSummary | null>(null);
  const [trades, setTrades] = useState<PaperTrade[]>([]);
  const [performance, setPerformance] = useState<DailyPerformance[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'positions' | 'trades'>('positions');

  // Trade form state
  const [showTradeModal, setShowTradeModal] = useState(false);
  const [tradeMode, setTradeMode] = useState<TradeMode>('buy-stock');
  const [tradeSymbol, setTradeSymbol] = useState('');
  const [tradeQuantity, setTradeQuantity] = useState('');
  const [tradePrice, setTradePrice] = useState('');
  const [tradeNotes, setTradeNotes] = useState('');
  // Option-specific fields
  const [optionType, setOptionType] = useState<'call' | 'put'>('call');
  const [strikePrice, setStrikePrice] = useState('');
  const [expiryDate, setExpiryDate] = useState('');
  const [premium, setPremium] = useState('');
  const [tradeLoading, setTradeLoading] = useState(false);
  const [tradeError, setTradeError] = useState<string | null>(null);
  const [tradeSuccess, setTradeSuccess] = useState<string | null>(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      const [portfolioData, tradesData, perfData] = await Promise.all([
        getPaperPortfolio(),
        getPaperTrades(50),
        getPaperPerformance(30),
      ]);
      setPortfolio(portfolioData);
      setTrades(tradesData.trades);
      setPerformance(perfData.data);
    } catch (err) {
      setError('Failed to fetch portfolio data');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleOpenTrade = (mode: TradeMode, position?: PaperPosition) => {
    setTradeMode(mode);
    setTradeError(null);
    setTradeSuccess(null);

    if (position) {
      setTradeSymbol(position.symbol);
      if (position.position_type !== 'stock') {
        setOptionType(position.position_type as 'call' | 'put');
        setStrikePrice(position.strike_price?.toString() || '');
        setExpiryDate(position.expiry_date || '');
      }
    } else {
      setTradeSymbol('');
      setTradeQuantity('');
      setTradePrice('');
      setTradeNotes('');
      setStrikePrice('');
      setExpiryDate('');
      setPremium('');
    }

    setShowTradeModal(true);
  };

  const handleTrade = async () => {
    try {
      setTradeLoading(true);
      setTradeError(null);
      setTradeSuccess(null);

      let result;

      if (tradeMode === 'buy-stock') {
        result = await buyStock({
          symbol: tradeSymbol.toUpperCase(),
          quantity: parseInt(tradeQuantity),
          price: tradePrice ? parseFloat(tradePrice) : undefined,
          notes: tradeNotes || undefined,
        });
      } else if (tradeMode === 'sell-stock') {
        result = await sellStock({
          symbol: tradeSymbol.toUpperCase(),
          quantity: parseInt(tradeQuantity),
          price: tradePrice ? parseFloat(tradePrice) : undefined,
          notes: tradeNotes || undefined,
        });
      } else if (tradeMode === 'buy-option') {
        result = await buyOption({
          symbol: tradeSymbol.toUpperCase(),
          option_type: optionType,
          strike_price: parseFloat(strikePrice),
          expiry_date: expiryDate,
          contracts: parseInt(tradeQuantity),
          premium: parseFloat(premium),
          notes: tradeNotes || undefined,
        });
      } else if (tradeMode === 'sell-option') {
        result = await sellOption({
          symbol: tradeSymbol.toUpperCase(),
          option_type: optionType,
          strike_price: parseFloat(strikePrice),
          expiry_date: expiryDate,
          contracts: parseInt(tradeQuantity),
          premium: parseFloat(premium),
          notes: tradeNotes || undefined,
        });
      }

      setTradeSuccess(result?.message || 'Trade executed successfully');
      await fetchData();

      setTimeout(() => {
        setShowTradeModal(false);
        setTradeSuccess(null);
      }, 1500);
    } catch (err: unknown) {
      const error = err as { response?: { data?: { detail?: string } } };
      setTradeError(error.response?.data?.detail || 'Trade failed');
    } finally {
      setTradeLoading(false);
    }
  };

  const handleReset = async () => {
    if (!confirm('Are you sure you want to reset the portfolio? This will delete all positions and trades.')) {
      return;
    }

    try {
      await resetPaperPortfolio();
      await fetchData();
    } catch (err) {
      console.error('Failed to reset portfolio:', err);
    }
  };

  const handleExportCSV = () => {
    if (trades.length === 0) {
      alert('No trades to export');
      return;
    }

    const headers = ['Date', 'Symbol', 'Type', 'Action', 'Quantity', 'Price', 'Total', 'Realized P&L', 'Notes'];
    const rows = trades.map((trade) => [
      trade.trade_date,
      trade.symbol,
      trade.position_type,
      trade.trade_type,
      trade.quantity,
      trade.price.toFixed(2),
      trade.total_amount.toFixed(2),
      trade.realized_pnl !== null ? trade.realized_pnl.toFixed(2) : '',
      trade.notes || '',
    ]);

    const csvContent = [
      headers.join(','),
      ...rows.map((row) => row.map((cell) => `"${cell}"`).join(',')),
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `trades_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    URL.revokeObjectURL(link.href);
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  };

  if (error) {
    return <div className="error">{error}</div>;
  }

  const isOptionTrade = tradeMode === 'buy-option' || tradeMode === 'sell-option';

  return (
    <div className="portfolio-page">
      <div className="page-header">
        <h1>Paper Trading Portfolio</h1>
        <div className="header-actions">
          <button className="btn btn-success" onClick={() => handleOpenTrade('buy-stock')}>
            Buy Stock
          </button>
          <button className="btn btn-primary" onClick={() => handleOpenTrade('buy-option')}>
            Buy Option
          </button>
          <button className="btn btn-secondary" onClick={handleExportCSV}>
            Export CSV
          </button>
          <button className="btn btn-outline" onClick={handleReset}>
            Reset
          </button>
        </div>
      </div>

      {portfolio && (
        <div className="summary-cards">
          <div className="summary-card">
            <span className="label">Cash Balance</span>
            <span className="value">${portfolio.cash_balance.toLocaleString()}</span>
          </div>
          <div className="summary-card">
            <span className="label">Positions Value</span>
            <span className="value">${portfolio.positions_value.toLocaleString()}</span>
          </div>
          <div className="summary-card">
            <span className="label">Total Value</span>
            <span className="value">${portfolio.total_value.toLocaleString()}</span>
          </div>
          <div className="summary-card">
            <span className="label">Total P&L</span>
            <span className={`value ${portfolio.total_pnl >= 0 ? 'text-success' : 'text-danger'}`}>
              ${portfolio.total_pnl.toLocaleString()}
              <small> ({portfolio.total_pnl_pct >= 0 ? '+' : ''}{portfolio.total_pnl_pct.toFixed(2)}%)</small>
            </span>
          </div>
        </div>
      )}

      {portfolio && (
        <div className="pnl-breakdown">
          <div className="pnl-item">
            <span className="label">Realized P&L</span>
            <span className={portfolio.realized_pnl >= 0 ? 'text-success' : 'text-danger'}>
              ${portfolio.realized_pnl.toLocaleString()}
            </span>
          </div>
          <div className="pnl-item">
            <span className="label">Unrealized P&L</span>
            <span className={portfolio.unrealized_pnl >= 0 ? 'text-success' : 'text-danger'}>
              ${portfolio.unrealized_pnl.toLocaleString()}
            </span>
          </div>
        </div>
      )}

      {portfolio && (
        <PortfolioAnalytics
          positions={portfolio.positions}
          trades={trades}
          totalValue={portfolio.total_value}
          initialBalance={portfolio.initial_balance}
        />
      )}

      {performance.length > 0 && (
        <div className="card">
          <div className="card-header">
            <h2 className="card-title">Performance</h2>
          </div>
          <div className="chart-container">
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={performance}>
                <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
                <XAxis
                  dataKey="date"
                  stroke="#94a3b8"
                  fontSize={12}
                  tickFormatter={(val) => val.slice(5)}
                />
                <YAxis stroke="#94a3b8" fontSize={12} />
                <Tooltip
                  formatter={(value: number) => [`$${value.toLocaleString()}`, 'Total Value']}
                />
                <Line
                  type="monotone"
                  dataKey="total_value"
                  stroke="#2563eb"
                  strokeWidth={2}
                  dot={false}
                />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      <div className="card">
        <div className="card-header">
          <div className="filter-tabs">
            <button
              className={`filter-tab ${activeTab === 'positions' ? 'active' : ''}`}
              onClick={() => setActiveTab('positions')}
            >
              Positions ({portfolio?.positions_count || 0})
            </button>
            <button
              className={`filter-tab ${activeTab === 'trades' ? 'active' : ''}`}
              onClick={() => setActiveTab('trades')}
            >
              Trade History ({trades.length})
            </button>
          </div>
        </div>

        {loading ? (
          <div className="loading">Loading...</div>
        ) : activeTab === 'positions' ? (
          portfolio && portfolio.positions.length > 0 ? (
            <div className="positions-table">
              <table>
                <thead>
                  <tr>
                    <th>Symbol</th>
                    <th>Type</th>
                    <th>Qty</th>
                    <th>Avg Cost</th>
                    <th>Current</th>
                    <th>Market Value</th>
                    <th>P&L</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {portfolio.positions.map((pos) => (
                    <tr key={pos.id}>
                      <td className="symbol">{pos.symbol}</td>
                      <td>
                        <span className={`position-badge position-badge--${pos.position_type}`}>
                          {pos.position_type === 'stock' ? 'Stock' : (
                            <>
                              {pos.position_type.toUpperCase()} ${pos.strike_price} {pos.expiry_date}
                            </>
                          )}
                        </span>
                      </td>
                      <td>{pos.quantity}</td>
                      <td>${pos.avg_cost.toFixed(2)}</td>
                      <td>${pos.current_price.toFixed(2)}</td>
                      <td>${pos.market_value.toLocaleString()}</td>
                      <td className={pos.unrealized_pnl >= 0 ? 'text-success' : 'text-danger'}>
                        ${pos.unrealized_pnl.toFixed(2)}
                        <small> ({pos.pnl_pct >= 0 ? '+' : ''}{pos.pnl_pct.toFixed(2)}%)</small>
                      </td>
                      <td>
                        <button
                          className="btn btn-sm btn-danger"
                          onClick={() => handleOpenTrade(
                            pos.position_type === 'stock' ? 'sell-stock' : 'sell-option',
                            pos
                          )}
                        >
                          Sell
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="no-investments">
              <p>No open positions</p>
              <p className="hint">Buy stocks or options to see them here</p>
            </div>
          )
        ) : trades.length > 0 ? (
          <div className="trades-table">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Symbol</th>
                  <th>Type</th>
                  <th>Action</th>
                  <th>Qty</th>
                  <th>Price</th>
                  <th>Total</th>
                  <th>Realized P&L</th>
                </tr>
              </thead>
              <tbody>
                {trades.map((trade) => (
                  <tr key={trade.id}>
                    <td>{formatDate(trade.trade_date)}</td>
                    <td className="symbol">{trade.symbol}</td>
                    <td>
                      <span className={`position-badge position-badge--${trade.position_type}`}>
                        {trade.position_type === 'stock' ? 'Stock' : (
                          <>
                            {trade.position_type.toUpperCase()} ${trade.strike_price}
                          </>
                        )}
                      </span>
                    </td>
                    <td>
                      <span className={`trade-badge trade-badge--${trade.trade_type}`}>
                        {trade.trade_type.toUpperCase()}
                      </span>
                    </td>
                    <td>{trade.quantity}</td>
                    <td>${trade.price.toFixed(2)}</td>
                    <td>${trade.total_amount.toLocaleString()}</td>
                    <td className={
                      trade.realized_pnl
                        ? trade.realized_pnl >= 0 ? 'text-success' : 'text-danger'
                        : ''
                    }>
                      {trade.realized_pnl !== null ? `$${trade.realized_pnl.toFixed(2)}` : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="no-investments">
            <p>No trades yet</p>
            <p className="hint">Execute a trade to see history here</p>
          </div>
        )}
      </div>

      {/* Trade Modal */}
      {showTradeModal && (
        <div className="modal-overlay" onClick={() => setShowTradeModal(false)}>
          <div className="trade-modal" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3>
                {tradeMode === 'buy-stock' && 'Buy Stock'}
                {tradeMode === 'sell-stock' && 'Sell Stock'}
                {tradeMode === 'buy-option' && 'Buy Option'}
                {tradeMode === 'sell-option' && 'Sell Option'}
              </h3>
              <button className="close-btn" onClick={() => setShowTradeModal(false)}>
                &times;
              </button>
            </div>

            <div className="modal-body">
              <div className="trade-type-tabs">
                <button
                  className={`type-tab ${!isOptionTrade ? 'active' : ''}`}
                  onClick={() => setTradeMode(tradeMode.includes('buy') ? 'buy-stock' : 'sell-stock')}
                >
                  Stock
                </button>
                <button
                  className={`type-tab ${isOptionTrade ? 'active' : ''}`}
                  onClick={() => setTradeMode(tradeMode.includes('buy') ? 'buy-option' : 'sell-option')}
                >
                  Option
                </button>
              </div>

              <div className="form-group">
                <label>Symbol</label>
                <input
                  type="text"
                  value={tradeSymbol}
                  onChange={(e) => setTradeSymbol(e.target.value.toUpperCase())}
                  placeholder="AAPL"
                />
              </div>

              {isOptionTrade && (
                <>
                  <div className="form-group">
                    <label>Option Type</label>
                    <div className="option-type-toggle">
                      <button
                        className={`toggle-btn ${optionType === 'call' ? 'active call' : ''}`}
                        onClick={() => setOptionType('call')}
                      >
                        Call
                      </button>
                      <button
                        className={`toggle-btn ${optionType === 'put' ? 'active put' : ''}`}
                        onClick={() => setOptionType('put')}
                      >
                        Put
                      </button>
                    </div>
                  </div>

                  <div className="form-row">
                    <div className="form-group">
                      <label>Strike Price</label>
                      <input
                        type="number"
                        value={strikePrice}
                        onChange={(e) => setStrikePrice(e.target.value)}
                        placeholder="150.00"
                        step="0.5"
                      />
                    </div>
                    <div className="form-group">
                      <label>Expiry Date</label>
                      <input
                        type="date"
                        value={expiryDate}
                        onChange={(e) => setExpiryDate(e.target.value)}
                      />
                    </div>
                  </div>

                  <div className="form-group">
                    <label>Premium (per contract)</label>
                    <input
                      type="number"
                      value={premium}
                      onChange={(e) => setPremium(e.target.value)}
                      placeholder="2.50"
                      step="0.01"
                    />
                  </div>
                </>
              )}

              <div className="form-row">
                <div className="form-group">
                  <label>{isOptionTrade ? 'Contracts' : 'Shares'}</label>
                  <input
                    type="number"
                    value={tradeQuantity}
                    onChange={(e) => setTradeQuantity(e.target.value)}
                    placeholder="10"
                    min="1"
                  />
                </div>
                {!isOptionTrade && (
                  <div className="form-group">
                    <label>Price (optional)</label>
                    <input
                      type="number"
                      value={tradePrice}
                      onChange={(e) => setTradePrice(e.target.value)}
                      placeholder="Market price"
                      step="0.01"
                    />
                  </div>
                )}
              </div>

              <div className="form-group">
                <label>Notes (optional)</label>
                <input
                  type="text"
                  value={tradeNotes}
                  onChange={(e) => setTradeNotes(e.target.value)}
                  placeholder="Trade reason..."
                />
              </div>

              {tradeError && <div className="trade-error">{tradeError}</div>}
              {tradeSuccess && <div className="trade-success">{tradeSuccess}</div>}

              {/* Cost/Proceeds Preview */}
              {tradeQuantity && (isOptionTrade ? premium : true) && (
                <div className="trade-preview">
                  {isOptionTrade ? (
                    <>
                      <span>
                        {tradeMode.includes('buy') ? 'Total Cost' : 'Total Proceeds'}:
                      </span>
                      <span className="preview-value">
                        ${(parseInt(tradeQuantity || '0') * parseFloat(premium || '0') * 100).toLocaleString()}
                      </span>
                    </>
                  ) : tradePrice ? (
                    <>
                      <span>
                        {tradeMode.includes('buy') ? 'Total Cost' : 'Total Proceeds'}:
                      </span>
                      <span className="preview-value">
                        ${(parseInt(tradeQuantity || '0') * parseFloat(tradePrice || '0')).toLocaleString()}
                      </span>
                    </>
                  ) : null}
                </div>
              )}
            </div>

            <div className="modal-footer">
              <button className="btn btn-outline" onClick={() => setShowTradeModal(false)}>
                Cancel
              </button>
              <button
                className={`btn ${tradeMode.includes('buy') ? 'btn-success' : 'btn-danger'}`}
                onClick={handleTrade}
                disabled={
                  tradeLoading ||
                  !tradeSymbol ||
                  !tradeQuantity ||
                  (isOptionTrade && (!premium || !strikePrice || !expiryDate))
                }
              >
                {tradeLoading ? 'Processing...' : (
                  tradeMode.includes('buy') ? 'Buy' : 'Sell'
                )}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
