import { formatDistanceToNow } from 'date-fns';
import type { NewsItem } from '../types';
import './NewsFeed.css';

interface Props {
  news: NewsItem[];
  loading?: boolean;
  showPriceImpact?: boolean;
  showSentiment?: boolean;
}

// Sentiment analysis keywords
const BULLISH_KEYWORDS = [
  'surge', 'soar', 'jump', 'rally', 'gain', 'rise', 'climb', 'boost',
  'beat', 'exceed', 'outperform', 'upgrade', 'bullish', 'positive',
  'growth', 'profit', 'record', 'high', 'strong', 'success', 'buy',
  'breakout', 'momentum', 'opportunity', 'innovative', 'expansion'
];

const BEARISH_KEYWORDS = [
  'fall', 'drop', 'decline', 'plunge', 'crash', 'sink', 'tumble',
  'miss', 'below', 'underperform', 'downgrade', 'bearish', 'negative',
  'loss', 'weak', 'concern', 'risk', 'warning', 'sell', 'cut',
  'layoff', 'lawsuit', 'investigation', 'fraud', 'recall', 'default'
];

function analyzeSentiment(title: string, summary?: string | null): 'bullish' | 'bearish' | 'neutral' {
  const text = `${title} ${summary || ''}`.toLowerCase();

  let bullishCount = 0;
  let bearishCount = 0;

  BULLISH_KEYWORDS.forEach((word) => {
    if (text.includes(word)) bullishCount++;
  });

  BEARISH_KEYWORDS.forEach((word) => {
    if (text.includes(word)) bearishCount++;
  });

  if (bullishCount > bearishCount && bullishCount >= 1) return 'bullish';
  if (bearishCount > bullishCount && bearishCount >= 1) return 'bearish';
  return 'neutral';
}

export default function NewsFeed({ news, loading, showPriceImpact = false, showSentiment = true }: Props) {
  if (loading) {
    return <div className="loading">Loading news...</div>;
  }

  if (news.length === 0) {
    return <div className="no-news">No news available</div>;
  }

  const getImpactClass = (item: NewsItem): string => {
    if (!showPriceImpact || !item.price_impact) return '';

    const { impact_level, direction } = item.price_impact;
    if (impact_level === 'normal') return '';

    const impactClass = impact_level === 'high'
      ? 'news-item--high-impact'
      : 'news-item--significant-impact';
    const directionClass = direction === 'up'
      ? 'news-item--impact-up'
      : 'news-item--impact-down';

    return `${impactClass} ${directionClass}`;
  };

  return (
    <div className="news-feed">
      {news.map((item, index) => {
        const priceImpact = item.price_impact;
        const hasSignificantImpact = priceImpact &&
          (priceImpact.impact_level === 'significant' || priceImpact.impact_level === 'high');
        const sentiment = showSentiment ? analyzeSentiment(item.title, item.summary) : 'neutral';

        return (
          <a
            key={index}
            href={item.url ?? '#'}
            target="_blank"
            rel="noopener noreferrer"
            className={`news-item ${getImpactClass(item)}`}
          >
            <div className="news-header">
              {item.stock_symbol && (
                <span className="news-symbol">{item.stock_symbol}</span>
              )}
              {showSentiment && sentiment !== 'neutral' && (
                <span className={`sentiment-badge sentiment-${sentiment}`}>
                  {sentiment === 'bullish' ? '↑ Bullish' : '↓ Bearish'}
                </span>
              )}
              {item.is_black_swan && (
                <span className="badge badge-danger">Black Swan</span>
              )}
              {showPriceImpact && priceImpact && hasSignificantImpact && (
                <span className={`badge ${priceImpact.direction === 'up' ? 'badge-success' : 'badge-danger'}`}>
                  <span className="price-impact-arrow">
                    {priceImpact.direction === 'up' ? '↑' : '↓'}
                  </span>
                  {priceImpact.price_change_pct > 0 ? '+' : ''}
                  {priceImpact.price_change_pct.toFixed(1)}%
                </span>
              )}
            </div>
            <h3 className="news-title">{item.title}</h3>
            {item.summary && (
              <p className="news-summary">{item.summary}</p>
            )}
            <div className="news-meta">
              <span className="news-source">{item.source || 'Unknown'}</span>
              <div className="news-meta-right">
                {showPriceImpact && priceImpact && hasSignificantImpact && (
                  <span className={`news-price-change ${priceImpact.direction === 'up' ? 'text-success' : 'text-danger'}`}>
                    ${Math.abs(priceImpact.price_change).toFixed(2)}
                  </span>
                )}
                {item.published_at && (
                  <span className="news-time">
                    {formatDistanceToNow(new Date(item.published_at), { addSuffix: true })}
                  </span>
                )}
              </div>
            </div>
          </a>
        );
      })}
    </div>
  );
}
