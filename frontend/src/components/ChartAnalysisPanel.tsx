import { useState, useEffect } from 'react';
import { getChartAnalysis, ChartAnalysis } from '../services/api';
import './ChartAnalysisPanel.css';

interface Props {
  symbol: string;
}

export default function ChartAnalysisPanel({ symbol }: Props) {
  const [analysis, setAnalysis] = useState<ChartAnalysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchAnalysis = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await getChartAnalysis(symbol);
        setAnalysis(data);
      } catch (err) {
        setError('Failed to load analysis');
        console.error(err);
      } finally {
        setLoading(false);
      }
    };

    if (symbol) {
      fetchAnalysis();
    }
  }, [symbol]);

  if (loading) {
    return (
      <div className="analysis-panel">
        <div className="analysis-loading">Analyzing chart patterns...</div>
      </div>
    );
  }

  if (error || !analysis) {
    return (
      <div className="analysis-panel">
        <div className="analysis-error">{error || 'No analysis available'}</div>
      </div>
    );
  }

  return (
    <div className="analysis-panel">
      {/* Overall Summary */}
      <div className={`analysis-summary signal-${analysis.overall_signal}`}>
        <div className="summary-header">
          <span className="summary-label">Technical Outlook</span>
          <span className={`summary-badge ${analysis.overall_signal}`}>
            {analysis.overall_signal.toUpperCase()}
          </span>
        </div>
        <p className="summary-text">{analysis.summary}</p>
        <div className="signal-counts">
          <span className="count bullish">{analysis.bullish_signals} Bullish</span>
          <span className="count bearish">{analysis.bearish_signals} Bearish</span>
        </div>
      </div>

      {/* Key Indicators */}
      <div className="analysis-section">
        <h4 className="section-title">Key Indicators</h4>
        <div className="indicators-grid">
          {analysis.indicators.rsi && (
            <div className="indicator">
              <span className="ind-label">RSI (14)</span>
              <span className={`ind-value ${
                analysis.indicators.rsi > 70 ? 'bearish' :
                analysis.indicators.rsi < 30 ? 'bullish' : ''
              }`}>
                {analysis.indicators.rsi}
              </span>
            </div>
          )}
          {analysis.indicators.sma_20 && (
            <div className="indicator">
              <span className="ind-label">SMA 20</span>
              <span className={`ind-value ${
                analysis.current_price > analysis.indicators.sma_20 ? 'bullish' : 'bearish'
              }`}>
                ${analysis.indicators.sma_20}
              </span>
            </div>
          )}
          {analysis.indicators.sma_50 && (
            <div className="indicator">
              <span className="ind-label">SMA 50</span>
              <span className={`ind-value ${
                analysis.current_price > analysis.indicators.sma_50 ? 'bullish' : 'bearish'
              }`}>
                ${analysis.indicators.sma_50}
              </span>
            </div>
          )}
          {analysis.indicators.bb_upper && analysis.indicators.bb_lower && (
            <div className="indicator">
              <span className="ind-label">BB Range</span>
              <span className="ind-value">
                ${analysis.indicators.bb_lower} - ${analysis.indicators.bb_upper}
              </span>
            </div>
          )}
        </div>
      </div>

      {/* Support & Resistance */}
      {(analysis.support_levels.length > 0 || analysis.resistance_levels.length > 0) && (
        <div className="analysis-section">
          <h4 className="section-title">Support & Resistance</h4>
          <div className="levels-grid">
            {analysis.resistance_levels.length > 0 && (
              <div className="levels-col">
                <span className="levels-label resistance">Resistance</span>
                {analysis.resistance_levels.map((level, i) => (
                  <span key={i} className="level resistance">${level}</span>
                ))}
              </div>
            )}
            {analysis.support_levels.length > 0 && (
              <div className="levels-col">
                <span className="levels-label support">Support</span>
                {analysis.support_levels.map((level, i) => (
                  <span key={i} className="level support">${level}</span>
                ))}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Patterns Detected */}
      {analysis.patterns.length > 0 && (
        <div className="analysis-section">
          <h4 className="section-title">Patterns Detected</h4>
          <div className="patterns-list">
            {analysis.patterns.map((pattern, i) => (
              <div key={i} className={`pattern-item signal-${pattern.signal}`}>
                <div className="pattern-header">
                  <span className="pattern-type">{pattern.type}</span>
                  <span className={`pattern-signal ${pattern.signal}`}>
                    {pattern.signal === 'bullish' ? '↑' : pattern.signal === 'bearish' ? '↓' : '–'}
                  </span>
                </div>
                <h5 className="pattern-title">{pattern.title}</h5>
                <p className="pattern-desc">{pattern.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Technical Signals */}
      {analysis.signals.length > 0 && (
        <div className="analysis-section">
          <h4 className="section-title">Technical Signals</h4>
          <div className="signals-list">
            {analysis.signals.map((signal, i) => (
              <div key={i} className={`signal-item signal-${signal.signal}`}>
                <div className="signal-header">
                  <span className="signal-type">{signal.type}</span>
                  <span className={`signal-indicator ${signal.signal}`}>
                    {signal.signal === 'bullish' ? '↑' : signal.signal === 'bearish' ? '↓' : '–'}
                  </span>
                </div>
                <h5 className="signal-title">{signal.title}</h5>
                <p className="signal-desc">{signal.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="analysis-footer">
        Last analyzed: {new Date(analysis.analyzed_at).toLocaleTimeString()}
      </div>
    </div>
  );
}
