import { useState } from 'react';
import './PriceAlertModal.css';

interface Props {
  symbol: string;
  currentPrice: number;
  onClose: () => void;
  onAddAlert: (symbol: string, targetPrice: number, direction: 'above' | 'below') => void;
}

export default function PriceAlertModal({ symbol, currentPrice, onClose, onAddAlert }: Props) {
  const [targetPrice, setTargetPrice] = useState(currentPrice.toFixed(2));
  const [direction, setDirection] = useState<'above' | 'below'>('above');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onAddAlert(symbol, parseFloat(targetPrice), direction);
    onClose();
  };

  return (
    <div className="alert-modal-overlay" onClick={onClose}>
      <div className="alert-modal" onClick={(e) => e.stopPropagation()}>
        <div className="alert-modal-header">
          <h3>Set Price Alert for {symbol}</h3>
          <button className="close-btn" onClick={onClose}>&times;</button>
        </div>

        <form onSubmit={handleSubmit} className="alert-form">
          <div className="current-price">
            Current: ${currentPrice.toFixed(2)}
          </div>

          <div className="form-group">
            <label>Alert when price goes</label>
            <div className="direction-toggle">
              <button
                type="button"
                className={`toggle-btn ${direction === 'above' ? 'active' : ''}`}
                onClick={() => setDirection('above')}
              >
                Above
              </button>
              <button
                type="button"
                className={`toggle-btn ${direction === 'below' ? 'active' : ''}`}
                onClick={() => setDirection('below')}
              >
                Below
              </button>
            </div>
          </div>

          <div className="form-group">
            <label>Target Price</label>
            <div className="price-input">
              <span>$</span>
              <input
                type="number"
                value={targetPrice}
                onChange={(e) => setTargetPrice(e.target.value)}
                step="0.01"
                min="0"
                autoFocus
              />
            </div>
          </div>

          <div className="alert-actions">
            <button type="button" className="btn btn-outline" onClick={onClose}>
              Cancel
            </button>
            <button type="submit" className="btn btn-primary">
              Set Alert
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
