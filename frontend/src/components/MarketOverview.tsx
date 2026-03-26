import { useState, useEffect } from 'react';
import { getMarketOverview, MarketIndex } from '../services/api';
import './MarketOverview.css';

export default function MarketOverview() {
  const [indices, setIndices] = useState<MarketIndex[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await getMarketOverview();
        setIndices(data);
      } catch (err) {
        console.error('Failed to fetch market overview:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
    // Refresh every 2 minutes
    const interval = setInterval(fetchData, 2 * 60 * 1000);
    return () => clearInterval(interval);
  }, []);

  if (loading) {
    return (
      <div className="market-overview">
        <div className="market-loading">Loading market data...</div>
      </div>
    );
  }

  return (
    <div className="market-overview">
      {indices.map((index) => (
        <div key={index.symbol} className="market-index">
          <span className="index-name">{index.name}</span>
          <span className="index-price">
            {index.current_price?.toLocaleString(undefined, {
              minimumFractionDigits: 2,
              maximumFractionDigits: 2,
            })}
          </span>
          <span
            className={`index-change ${
              index.price_change_pct >= 0 ? 'positive' : 'negative'
            }`}
          >
            {index.price_change_pct >= 0 ? '+' : ''}
            {index.price_change_pct?.toFixed(2)}%
          </span>
        </div>
      ))}
    </div>
  );
}
