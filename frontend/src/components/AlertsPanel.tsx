import { PriceAlert } from '../hooks/usePriceAlerts';
import './AlertsPanel.css';

interface Props {
  alerts: PriceAlert[];
  onRemove: (id: string) => void;
}

export default function AlertsPanel({ alerts, onRemove }: Props) {
  if (alerts.length === 0) return null;

  return (
    <div className="alerts-panel">
      <div className="alerts-header">
        <h3>Active Price Alerts</h3>
        <span className="alerts-count">{alerts.length}</span>
      </div>
      <div className="alerts-list">
        {alerts.map((alert) => (
          <div key={alert.id} className="alert-item">
            <div className="alert-info">
              <span className="alert-symbol">{alert.symbol}</span>
              <span className="alert-condition">
                {alert.direction === 'above' ? '>' : '<'} ${alert.targetPrice.toFixed(2)}
              </span>
            </div>
            <button
              className="alert-remove"
              onClick={() => onRemove(alert.id)}
              title="Remove alert"
            >
              &times;
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
