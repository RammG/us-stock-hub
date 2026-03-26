import { useState } from 'react';
import { buyStock } from '../services/api';
import './QuickTradeModal.css';

interface Props {
  symbol: string;
  onClose: () => void;
  onSuccess: () => void;
}

export default function QuickTradeModal({ symbol, onClose, onSuccess }: Props) {
  const [quantity, setQuantity] = useState('10');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    try {
      setLoading(true);
      setError(null);
      await buyStock({
        symbol,
        quantity: parseInt(quantity),
      });
      onSuccess();
    } catch (err: unknown) {
      const error = err as { response?: { data?: { detail?: string } } };
      setError(error.response?.data?.detail || 'Trade failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="quick-trade-overlay" onClick={onClose}>
      <div className="quick-trade-modal" onClick={(e) => e.stopPropagation()}>
        <div className="quick-trade-header">
          <h3>Buy {symbol}</h3>
          <button className="close-btn" onClick={onClose}>&times;</button>
        </div>

        <form onSubmit={handleSubmit} className="quick-trade-form">
          <div className="form-group">
            <label>Shares</label>
            <input
              type="number"
              value={quantity}
              onChange={(e) => setQuantity(e.target.value)}
              min="1"
              autoFocus
            />
          </div>

          {error && <div className="trade-error">{error}</div>}

          <div className="quick-trade-actions">
            <button type="button" className="btn btn-outline" onClick={onClose}>
              Cancel
            </button>
            <button
              type="submit"
              className="btn btn-success"
              disabled={loading || !quantity}
            >
              {loading ? 'Buying...' : 'Buy at Market'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
