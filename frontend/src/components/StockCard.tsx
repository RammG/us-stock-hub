import type { Stock } from '../types';
import './StockCard.css';

interface Props {
  stock: Stock;
  onClick?: () => void;
  isWatched?: boolean;
  onToggleWatch?: (symbol: string) => void;
  onBuy?: (symbol: string) => void;
  onSetAlert?: (symbol: string) => void;
}

export default function StockCard({ stock, onClick, isWatched, onToggleWatch, onBuy, onSetAlert }: Props) {
  const priceChange = stock.price_change ?? 0;
  const priceChangePct = stock.price_change_pct ?? 0;
  const isPositive = priceChange >= 0;

  const formatNumber = (num: number | null) => {
    if (num === null) return '-';
    if (num >= 1e12) return `$${(num / 1e12).toFixed(2)}T`;
    if (num >= 1e9) return `$${(num / 1e9).toFixed(2)}B`;
    if (num >= 1e6) return `$${(num / 1e6).toFixed(2)}M`;
    return `$${num.toFixed(2)}`;
  };

  const formatVolume = (vol: number | null) => {
    if (vol === null) return '-';
    if (vol >= 1e6) return `${(vol / 1e6).toFixed(2)}M`;
    if (vol >= 1e3) return `${(vol / 1e3).toFixed(1)}K`;
    return vol.toString();
  };

  const handleWatchClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    onToggleWatch?.(stock.symbol);
  };

  const handleBuyClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    onBuy?.(stock.symbol);
  };

  const handleAlertClick = (e: React.MouseEvent) => {
    e.stopPropagation();
    onSetAlert?.(stock.symbol);
  };

  return (
    <div className="stock-card" onClick={onClick}>
      <div className="stock-header">
        <div>
          <div className="stock-symbol">{stock.symbol}</div>
          <div className="stock-name">{stock.name}</div>
        </div>
        <div className="stock-header-right">
          {onSetAlert && (
            <button
              className="alert-btn"
              onClick={handleAlertClick}
              title="Set price alert"
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
                <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
              </svg>
            </button>
          )}
          {onToggleWatch && (
            <button
              className={`watch-btn ${isWatched ? 'watched' : ''}`}
              onClick={handleWatchClick}
              title={isWatched ? 'Remove from watchlist' : 'Add to watchlist'}
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill={isWatched ? 'currentColor' : 'none'} stroke="currentColor" strokeWidth="2">
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/>
              </svg>
            </button>
          )}
          <div className={`stock-change ${isPositive ? 'positive' : 'negative'}`}>
            {isPositive ? '+' : ''}{priceChangePct.toFixed(2)}%
          </div>
        </div>
      </div>
      <div className="stock-price">
        ${stock.current_price?.toFixed(2) ?? '-'}
      </div>
      <div className="stock-details">
        <div className="stock-detail">
          <span className="label">Volume</span>
          <span className="value">{formatVolume(stock.volume)}</span>
        </div>
        <div className="stock-detail">
          <span className="label">Avg Vol</span>
          <span className="value">{formatVolume(stock.avg_volume)}</span>
        </div>
        <div className="stock-detail">
          <span className="label">Mkt Cap</span>
          <span className="value">{formatNumber(stock.market_cap)}</span>
        </div>
      </div>
      {onBuy && (
        <button className="quick-buy-btn" onClick={handleBuyClick}>
          Buy
        </button>
      )}
    </div>
  );
}
