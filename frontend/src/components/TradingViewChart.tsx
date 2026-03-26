import { useEffect, useRef, memo } from 'react';
import './TradingViewChart.css';

interface Props {
  symbol: string;
  theme?: 'light' | 'dark';
  compareSymbols?: string[];
}

function TradingViewChart({ symbol, theme = 'light', compareSymbols = [] }: Props) {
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

    // Build studies array with compare symbols
    const studies = [
      "STD;EMA",
      "STD;EMA",
      "STD;EMA",
      "STD;EMA",
      "STD;Bollinger_Bands",
      "STD;RSI"
    ];

    // Add compare symbols as studies
    compareSymbols.forEach((compareSymbol) => {
      studies.push(`STD;Compare@tv-basicstudies-144`);
    });

    // Build studies_overrides including compare symbols
    const studiesOverrides: Record<string, unknown> = {
      "moving average exponential.length": 10,
      "moving average exponential.plot.color": "#2962FF",
      "moving average exponential@1.length": 25,
      "moving average exponential@1.plot.color": "#FF6D00",
      "moving average exponential@2.length": 75,
      "moving average exponential@2.plot.color": "#E91E63",
      "moving average exponential@3.length": 100,
      "moving average exponential@3.plot.color": "#9C27B0"
    };

    // Add compare symbol configurations
    const compareColors = ['#16a34a', '#dc2626'];
    compareSymbols.forEach((compareSymbol, index) => {
      const suffix = index === 0 ? '' : `@${index}`;
      studiesOverrides[`compare${suffix}.symbol`] = compareSymbol;
      studiesOverrides[`compare${suffix}.plot.color`] = compareColors[index] || '#8b5cf6';
    });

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
      theme: theme,
      style: '1',
      locale: 'en',
      enable_publishing: false,
      allow_symbol_change: false,
      hide_side_toolbar: false,
      calendar: false,
      studies: studies,
      studies_overrides: studiesOverrides,
      support_host: 'https://www.tradingview.com'
    });

    containerRef.current.appendChild(script);

    return () => {
      if (containerRef.current) {
        containerRef.current.innerHTML = '';
      }
    };
  }, [symbol, theme, compareSymbols.join(',')]);

  return (
    <div className="tradingview-chart-container">
      <div className="tradingview-widget-container" ref={containerRef} />
    </div>
  );
}

export default memo(TradingViewChart);
