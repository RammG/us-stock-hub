import { useEffect, useRef } from 'react';
import './ChartModal.css';

interface Props {
  symbol: string;
  onClose: () => void;
}

export default function ChartModal({ symbol, onClose }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // Clear previous widget
    containerRef.current.innerHTML = '';

    // Create container div for widget
    const widgetDiv = document.createElement('div');
    widgetDiv.className = 'tradingview-widget-container__widget';
    widgetDiv.style.height = '100%';
    widgetDiv.style.width = '100%';
    containerRef.current.appendChild(widgetDiv);

    // Create script element for TradingView widget
    const script = document.createElement('script');
    script.src = 'https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';
    script.type = 'text/javascript';
    script.async = true;
    script.innerHTML = JSON.stringify({
      autosize: true,
      symbol: symbol,
      interval: 'D',
      timezone: 'America/New_York',
      theme: 'light',
      style: '1',
      locale: 'en',
      range: '1M',
      enable_publishing: false,
      allow_symbol_change: false,
      hide_side_toolbar: false,
      hide_top_toolbar: false,
      calendar: false,
      studies: [
        "STD;EMA",
        "STD;EMA",
        "STD;EMA",
        "STD;EMA",
        "STD;Bollinger_Bands",
        "STD;RSI"
      ],
      studies_overrides: {
        "moving average exponential.length": 10,
        "moving average exponential.plot.color": "#2962FF",
        "moving average exponential@1.length": 25,
        "moving average exponential@1.plot.color": "#FF6D00",
        "moving average exponential@2.length": 75,
        "moving average exponential@2.plot.color": "#E91E63",
        "moving average exponential@3.length": 100,
        "moving average exponential@3.plot.color": "#9C27B0"
      },
      support_host: 'https://www.tradingview.com'
    });

    containerRef.current.appendChild(script);

    // Close on escape key
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    document.addEventListener('keydown', handleEscape);

    return () => {
      document.removeEventListener('keydown', handleEscape);
      if (containerRef.current) {
        containerRef.current.innerHTML = '';
      }
    };
  }, [symbol, onClose]);

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3 className="modal-title">{symbol} - Last 30 Days</h3>
          <button className="modal-close" onClick={onClose}>×</button>
        </div>
        <div className="modal-body">
          <div className="tradingview-widget-container" ref={containerRef} />
        </div>
      </div>
    </div>
  );
}
