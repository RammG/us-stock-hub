import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import StockCard from '../components/StockCard';
import NewsFeed from '../components/NewsFeed';
import BlackSwanAlert from '../components/BlackSwanAlert';
import ChartModal from '../components/ChartModal';
import MarketOverview from '../components/MarketOverview';
import QuickTradeModal from '../components/QuickTradeModal';
import PriceAlertModal from '../components/PriceAlertModal';
import AlertsPanel from '../components/AlertsPanel';
import EarningsCalendar from '../components/EarningsCalendar';
import SectorHeatmap from '../components/SectorHeatmap';
import { getStocks, getAIStocks, getPremarketNews, getBlackSwanEvents } from '../services/api';
import { useWatchlist } from '../hooks/useWatchlist';
import { usePriceAlerts } from '../hooks/usePriceAlerts';
import type { Stock, NewsItem, BlackSwanEvent } from '../types';
import './Home.css';

export default function Home() {
  const [stocks, setStocks] = useState<Stock[]>([]);
  const [aiStocks, setAIStocks] = useState<Stock[]>([]);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [events, setEvents] = useState<BlackSwanEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [lastRefresh, setLastRefresh] = useState<Date>(new Date());
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null);
  const [tradeSymbol, setTradeSymbol] = useState<string | null>(null);
  const [showWatchlist, setShowWatchlist] = useState(false);
  const [alertSymbol, setAlertSymbol] = useState<string | null>(null);

  const { watchlist, addToWatchlist, removeFromWatchlist, toggleWatchlist, isInWatchlist } = useWatchlist();
  const [watchlistInput, setWatchlistInput] = useState('');
  const { activeAlerts, addAlert, removeAlert, checkAlerts } = usePriceAlerts();
  const navigate = useNavigate();

  const fetchData = async () => {
    try {
      setLoading(true);
      const [stocksData, aiStocksData, newsData, eventsData] = await Promise.all([
        getStocks(),
        getAIStocks(),
        getPremarketNews(15),
        getBlackSwanEvents(),
      ]);

      setStocks(stocksData);
      setAIStocks(aiStocksData);
      setNews(newsData.news);
      setEvents(eventsData.events);
      setLastRefresh(new Date());
      setError(null);

      // Check price alerts
      const allStockPrices: Record<string, number> = {};
      [...stocksData, ...aiStocksData].forEach((s) => {
        if (s.current_price) allStockPrices[s.symbol] = s.current_price;
      });
      checkAlerts(allStockPrices);
    } catch (err) {
      setError('Failed to fetch data. Make sure the backend is running.');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();

    // Auto-refresh every 5 minutes
    const interval = setInterval(fetchData, 5 * 60 * 1000);
    return () => clearInterval(interval);
  }, []);

  // Combine all stocks for watchlist lookup
  const allStocks = [...aiStocks, ...stocks];
  const watchedStocks = allStocks.filter((s) => isInWatchlist(s.symbol));

  const handleAddToWatchlist = () => {
    const symbol = watchlistInput.toUpperCase().trim();
    if (symbol) {
      addToWatchlist(symbol);
      setWatchlistInput('');
      setShowWatchlist(true);
    }
  };

  if (error) {
    return (
      <div className="error">
        {error}
        <button className="btn btn-primary" onClick={fetchData} style={{ marginLeft: '1rem' }}>
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="home">
      <div className="page-header">
        <h1>Pre-Market Dashboard</h1>
        <div className="refresh-info">
          <span>Last updated: {lastRefresh.toLocaleTimeString()}</span>
          <button className="btn btn-secondary" onClick={fetchData} disabled={loading}>
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>
      </div>

      <MarketOverview />

      <AlertsPanel alerts={activeAlerts} onRemove={removeAlert} />

      {allStocks.length > 0 && <SectorHeatmap stocks={allStocks} />}

      {events.length > 0 && (
        <section className="section">
          <div className="card">
            <div className="card-header">
              <h2 className="card-title">Black Swan Alerts</h2>
              <span className="badge badge-danger">{events.length} Events</span>
            </div>
            <BlackSwanAlert events={events} loading={loading} />
          </div>
        </section>
      )}

      {/* Watchlist Section */}
      <section className="section">
        <div className="section-header">
          <h2 className="section-title">
            Watchlist
            <span className="section-badge">{watchlist.length}</span>
          </h2>
          <div className="watchlist-controls">
            <div className="watchlist-add">
              <input
                type="text"
                value={watchlistInput}
                onChange={(e) => setWatchlistInput(e.target.value.toUpperCase())}
                onKeyDown={(e) => e.key === 'Enter' && handleAddToWatchlist()}
                placeholder="Symbol..."
                className="watchlist-input"
              />
              <button
                className="btn btn-icon btn-primary"
                onClick={handleAddToWatchlist}
                disabled={!watchlistInput.trim()}
                title="Add to watchlist"
              >
                +
              </button>
            </div>
            {watchlist.length > 0 && (
              <button
                className="btn btn-link"
                onClick={() => setShowWatchlist(!showWatchlist)}
              >
                {showWatchlist ? 'Hide' : 'Show'}
              </button>
            )}
          </div>
        </div>
        {showWatchlist && watchlist.length > 0 ? (
          <div className="watchlist-grid">
            {watchlist.map((symbol) => {
              const stock = allStocks.find((s) => s.symbol === symbol);
              return stock ? (
                <StockCard
                  key={symbol}
                  stock={stock}
                  onClick={() => setSelectedSymbol(symbol)}
                  isWatched={true}
                  onToggleWatch={toggleWatchlist}
                  onBuy={(s) => setTradeSymbol(s)}
                  onSetAlert={(s) => setAlertSymbol(s)}
                />
              ) : (
                <div key={symbol} className="watchlist-item-simple">
                  <span className="watchlist-symbol">{symbol}</span>
                  <button
                    className="btn btn-icon-sm btn-danger"
                    onClick={() => removeFromWatchlist(symbol)}
                    title="Remove from watchlist"
                  >
                    ×
                  </button>
                </div>
              );
            })}
          </div>
        ) : watchlist.length === 0 ? (
          <div className="empty-watchlist">
            <p>Your watchlist is empty</p>
            <p className="hint">Add symbols above or click the star icon on any stock card</p>
          </div>
        ) : null}
      </section>

      <section className="section">
        <h2 className="section-title">AI Stocks</h2>
        <div className="grid grid-cols-4">
          {loading && aiStocks.length === 0 ? (
            <div className="loading">Loading AI stocks...</div>
          ) : (
            aiStocks.map((stock) => (
              <StockCard
                key={stock.symbol}
                stock={stock}
                onClick={() => setSelectedSymbol(stock.symbol)}
                isWatched={isInWatchlist(stock.symbol)}
                onToggleWatch={toggleWatchlist}
                onBuy={(symbol) => setTradeSymbol(symbol)}
                onSetAlert={(symbol) => setAlertSymbol(symbol)}
              />
            ))
          )}
        </div>
      </section>

      <section className="section">
        <h2 className="section-title">Retail Stocks</h2>
        <div className="grid grid-cols-4">
          {loading && stocks.length === 0 ? (
            <div className="loading">Loading stocks...</div>
          ) : (
            stocks.map((stock) => (
              <StockCard
                key={stock.symbol}
                stock={stock}
                onClick={() => setSelectedSymbol(stock.symbol)}
                isWatched={isInWatchlist(stock.symbol)}
                onToggleWatch={toggleWatchlist}
                onBuy={(symbol) => setTradeSymbol(symbol)}
                onSetAlert={(symbol) => setAlertSymbol(symbol)}
              />
            ))
          )}
        </div>
      </section>

      <section className="section news-earnings-section">
        <div className="card news-card">
          <div className="card-header">
            <h2 className="card-title">Latest News</h2>
          </div>
          <NewsFeed news={news} loading={loading && news.length === 0} />
        </div>
        <div className="card earnings-card">
          <div className="card-header">
            <h2 className="card-title">Upcoming Earnings</h2>
          </div>
          <EarningsCalendar />
        </div>
      </section>

      {selectedSymbol && (
        <ChartModal
          symbol={selectedSymbol}
          onClose={() => setSelectedSymbol(null)}
        />
      )}

      {tradeSymbol && (
        <QuickTradeModal
          symbol={tradeSymbol}
          onClose={() => setTradeSymbol(null)}
          onSuccess={() => {
            setTradeSymbol(null);
            navigate('/portfolio');
          }}
        />
      )}

      {alertSymbol && (
        <PriceAlertModal
          symbol={alertSymbol}
          currentPrice={
            allStocks.find((s) => s.symbol === alertSymbol)?.current_price || 0
          }
          onClose={() => setAlertSymbol(null)}
          onAddAlert={addAlert}
        />
      )}
    </div>
  );
}
