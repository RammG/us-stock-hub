import { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import TradingViewChart from '../components/TradingViewChart';
import NewsFeed from '../components/NewsFeed';
import ChartAnalysisPanel from '../components/ChartAnalysisPanel';
import SymbolInput from '../components/SymbolInput';
import { getCorrelatedStockNews } from '../services/api';
import type { NewsItem } from '../types';
import './ChartView.css';

export default function ChartView() {
  const { symbol: urlSymbol } = useParams<{ symbol?: string }>();
  const navigate = useNavigate();

  const [activeSymbol, setActiveSymbol] = useState<string | null>(
    urlSymbol?.toUpperCase() || null
  );
  const [compareSymbols, setCompareSymbols] = useState<string[]>([]);
  const [compareInput, setCompareInput] = useState('');
  const [showCompare, setShowCompare] = useState(false);
  const [news, setNews] = useState<NewsItem[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'news' | 'analysis'>('analysis');

  const fetchNews = useCallback(async (symbol: string) => {
    try {
      setLoading(true);
      setError(null);
      const data = await getCorrelatedStockNews(symbol, 10);
      setNews(data.news);
    } catch (err) {
      setError(`Failed to fetch news for ${symbol}`);
      setNews([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    if (activeSymbol) {
      fetchNews(activeSymbol);
    }
  }, [activeSymbol, fetchNews]);

  const handleSymbolSubmit = (symbol: string) => {
    setActiveSymbol(symbol);
    setCompareSymbols([]);
    navigate(`/chart/${symbol}`, { replace: true });
  };

  const handleAddCompare = () => {
    const symbol = compareInput.toUpperCase().trim();
    if (symbol && !compareSymbols.includes(symbol) && symbol !== activeSymbol && compareSymbols.length < 2) {
      setCompareSymbols([...compareSymbols, symbol]);
      setCompareInput('');
    }
  };

  const handleRemoveCompare = (symbol: string) => {
    setCompareSymbols(compareSymbols.filter((s) => s !== symbol));
  };

  const allSymbols = activeSymbol ? [activeSymbol, ...compareSymbols] : [];

  return (
    <div className="chart-view">
      <div className="page-header">
        <h1>Chart & News</h1>
        {activeSymbol && (
          <button
            className={`btn ${showCompare ? 'btn-primary' : 'btn-outline'}`}
            onClick={() => setShowCompare(!showCompare)}
          >
            Compare Stocks
          </button>
        )}
      </div>

      <SymbolInput
        onSubmit={handleSymbolSubmit}
        initialValue={activeSymbol || ''}
        loading={loading}
      />

      {showCompare && activeSymbol && (
        <div className="compare-section">
          <div className="compare-input-row">
            <input
              type="text"
              value={compareInput}
              onChange={(e) => setCompareInput(e.target.value.toUpperCase())}
              onKeyDown={(e) => e.key === 'Enter' && handleAddCompare()}
              placeholder="Add symbol to compare..."
              className="compare-input"
              disabled={compareSymbols.length >= 2}
            />
            <button
              className="btn btn-sm btn-primary"
              onClick={handleAddCompare}
              disabled={!compareInput || compareSymbols.length >= 2}
            >
              Add
            </button>
          </div>
          {compareSymbols.length > 0 && (
            <div className="compare-tags">
              <span className="compare-tag primary">{activeSymbol}</span>
              {compareSymbols.map((symbol) => (
                <span key={symbol} className="compare-tag">
                  {symbol}
                  <button
                    className="remove-tag"
                    onClick={() => handleRemoveCompare(symbol)}
                  >
                    &times;
                  </button>
                </span>
              ))}
            </div>
          )}
          {compareSymbols.length >= 2 && (
            <p className="compare-limit">Maximum 3 symbols can be compared</p>
          )}
        </div>
      )}

      {activeSymbol ? (
        <div className={`split-view ${compareSymbols.length > 0 ? 'compare-mode' : ''}`}>
          <div className="split-panel chart-panel">
            <div className="panel-header">
              <h2 className="panel-title">
                {compareSymbols.length > 0
                  ? `Comparing: ${allSymbols.join(' vs ')}`
                  : `${activeSymbol} Chart`}
              </h2>
            </div>
            <div className="panel-content">
              <TradingViewChart
                symbol={activeSymbol}
                compareSymbols={compareSymbols}
              />
            </div>
          </div>

          <div className="split-panel side-panel">
            <div className="panel-tabs">
              <button
                className={`panel-tab ${activeTab === 'analysis' ? 'active' : ''}`}
                onClick={() => setActiveTab('analysis')}
              >
                Technical Analysis
              </button>
              <button
                className={`panel-tab ${activeTab === 'news' ? 'active' : ''}`}
                onClick={() => setActiveTab('news')}
              >
                News ({news.length})
              </button>
            </div>
            <div className="panel-content">
              {activeTab === 'analysis' ? (
                <ChartAnalysisPanel symbol={activeSymbol} />
              ) : (
                <div className="news-content">
                  {error ? (
                    <div className="error">{error}</div>
                  ) : (
                    <NewsFeed news={news} loading={loading} showPriceImpact={true} />
                  )}
                </div>
              )}
            </div>
          </div>
        </div>
      ) : (
        <div className="empty-state card">
          <h3>Enter a Stock Symbol</h3>
          <p>Type a ticker symbol above to view its chart and related news.</p>
        </div>
      )}
    </div>
  );
}
