import { useState, FormEvent } from 'react';
import './SymbolInput.css';

interface Props {
  onSubmit: (symbol: string) => void;
  initialValue?: string;
  loading?: boolean;
}

export default function SymbolInput({ onSubmit, initialValue = '', loading }: Props) {
  const [value, setValue] = useState(initialValue);
  const [error, setError] = useState<string | null>(null);

  const validateSymbol = (symbol: string): boolean => {
    // Basic validation: 1-5 uppercase letters
    const regex = /^[A-Za-z]{1,5}$/;
    return regex.test(symbol);
  };

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim().toUpperCase();

    if (!trimmed) {
      setError('Please enter a stock symbol');
      return;
    }

    if (!validateSymbol(trimmed)) {
      setError('Invalid symbol format (1-5 letters)');
      return;
    }

    setError(null);
    onSubmit(trimmed);
  };

  return (
    <form className="symbol-input-form" onSubmit={handleSubmit}>
      <div className="symbol-input-wrapper">
        <input
          type="text"
          className="symbol-input"
          placeholder="Enter symbol (e.g., AAPL)"
          value={value}
          onChange={(e) => setValue(e.target.value.toUpperCase())}
          maxLength={5}
          disabled={loading}
        />
        <button
          type="submit"
          className="btn btn-primary symbol-submit"
          disabled={loading}
        >
          {loading ? 'Loading...' : 'View Chart'}
        </button>
      </div>
      {error && <div className="symbol-error">{error}</div>}
    </form>
  );
}
