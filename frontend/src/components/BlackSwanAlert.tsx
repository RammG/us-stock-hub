import type { BlackSwanEvent } from '../types';
import './BlackSwanAlert.css';

interface Props {
  events: BlackSwanEvent[];
  loading?: boolean;
}

export default function BlackSwanAlert({ events, loading }: Props) {
  if (loading) {
    return <div className="loading">Scanning for events...</div>;
  }

  if (events.length === 0) {
    return (
      <div className="no-events">
        No black swan events detected
      </div>
    );
  }

  const getTypeLabel = (type: string) => {
    switch (type) {
      case 'volume_spike':
        return 'Volume Spike';
      case 'price_gap':
        return 'Price Gap';
      case 'premarket_movement':
        return 'Pre-Market Move';
      default:
        return type;
    }
  };

  const getSeverityClass = (severity: number) => {
    if (severity >= 80) return 'critical';
    if (severity >= 60) return 'high';
    if (severity >= 40) return 'medium';
    return 'low';
  };

  return (
    <div className="black-swan-alerts">
      {events.map((event, index) => (
        <div
          key={index}
          className={`alert-item ${getSeverityClass(event.severity)}`}
        >
          <div className="alert-header">
            <span className="alert-symbol">{event.symbol}</span>
            <span className="alert-type">{getTypeLabel(event.type)}</span>
            <span className="alert-severity">
              Severity: {event.severity.toFixed(0)}
            </span>
          </div>
          <p className="alert-description">{event.description}</p>
          {event.direction && (
            <span className={`direction ${event.direction}`}>
              {event.direction === 'up' ? 'Bullish' : 'Bearish'}
            </span>
          )}
        </div>
      ))}
    </div>
  );
}
