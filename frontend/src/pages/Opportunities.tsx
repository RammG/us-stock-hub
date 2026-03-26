import { useState, useEffect } from 'react';
import { scanShortTermOpportunities, scanLongTermOpportunities, type ScannedOpportunity } from '../services/api';
import ChartModal from '../components/ChartModal';
import './Opportunities.css';

export default function Opportunities() {
  const [shortTermOpps, setShortTermOpps] = useState<ScannedOpportunity[]>([]);
  const [longTermOpps, setLongTermOpps] = useState<ScannedOpportunity[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null);
  const [expandedOpp, setExpandedOpp] = useState<string | null>(null);

  const fetchOpportunities = async () => {
    try {
      setLoading(true);
      setError(null);

      const [shortTerm, longTerm] = await Promise.all([
        scanShortTermOpportunities(),
        scanLongTermOpportunities(),
      ]);

      setShortTermOpps(shortTerm.opportunities);
      setLongTermOpps(longTerm.opportunities);
    } catch (err) {
      setError('Failed to scan for opportunities');
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOpportunities();
  }, []);

  const getSignalColor = (signal: string) => {
    switch (signal) {
      case 'bullish': return 'success';
      case 'bearish': return 'danger';
      default: return 'warning';
    }
  };

  const getSignalIcon = (signal: string) => {
    switch (signal) {
      case 'bullish': return '↑';
      case 'bearish': return '↓';
      default: return '→';
    }
  };

  const getConfidenceColor = (confidence: string) => {
    switch (confidence) {
      case 'high': return 'success';
      case 'medium': return 'warning';
      default: return 'info';
    }
  };

  const toggleExpand = (key: string, e: React.MouseEvent) => {
    e.stopPropagation();
    setExpandedOpp(expandedOpp === key ? null : key);
  };

  const OpportunityCard = ({ opp, index }: { opp: ScannedOpportunity; index: number }) => {
    const key = `${opp.symbol}-${opp.signal_type}-${index}`;
    const isExpanded = expandedOpp === key;
    const strategy = opp.strategy;

    return (
      <div className={`opp-card opp-card--${opp.signal}`}>
        <div className="opp-card-header" onClick={() => setSelectedSymbol(opp.symbol)}>
          <div className="opp-symbol-info">
            <span className="opp-symbol">{opp.symbol}</span>
            <span className="opp-price">${opp.current_price.toFixed(2)}</span>
            {opp.premarket_change_pct && (
              <span className={`opp-premarket ${opp.premarket_change_pct > 0 ? 'text-success' : 'text-danger'}`}>
                {opp.premarket_change_pct > 0 ? '+' : ''}{opp.premarket_change_pct.toFixed(1)}% PM
              </span>
            )}
          </div>
          <span className={`badge badge-${getSignalColor(opp.signal)}`}>
            {getSignalIcon(opp.signal)} {opp.signal}
          </span>
        </div>

        <div className="opp-signal-type">{opp.signal_type.replace(/_/g, ' ')}</div>
        <p className="opp-description">{opp.description}</p>

        <div className="opp-targets">
          <div className="opp-target">
            <span className="label">Entry</span>
            <span className="value">${opp.entry_price.toFixed(2)}</span>
          </div>
          <div className="opp-target">
            <span className="label">Target</span>
            <span className="value text-success">${opp.target_price.toFixed(2)}</span>
          </div>
          <div className="opp-target">
            <span className="label">Stop</span>
            <span className="value text-danger">${opp.stop_loss.toFixed(2)}</span>
          </div>
        </div>

        {/* Strategy Summary */}
        {strategy && (
          <div className="opp-strategy-summary">
            <div className="strategy-header">
              <span className={`strategy-rec strategy-rec--${strategy.position_type}`}>
                {strategy.recommendation}
              </span>
              <span className={`badge badge-${getConfidenceColor(strategy.confidence)}`}>
                {strategy.confidence} confidence
              </span>
            </div>
            <div className="strategy-timing">{strategy.entry_timing}</div>

            <button
              className="strategy-expand-btn"
              onClick={(e) => toggleExpand(key, e)}
            >
              {isExpanded ? '▼ Hide Strategies' : '▶ Show Option Strategies'}
            </button>

            {isExpanded && (
              <div className="strategy-details">
                <div className="option-strategies">
                  {strategy.option_strategies.map((opt, i) => (
                    <div key={i} className="option-strategy">
                      <div className="opt-name">{opt.name}</div>
                      <div className="opt-desc">{opt.description}</div>
                      <div className="opt-risk-reward">
                        <span className="opt-risk">Risk: {opt.risk}</span>
                        <span className="opt-reward">Reward: {opt.reward}</span>
                      </div>
                    </div>
                  ))}
                </div>

                {strategy.notes.length > 0 && (
                  <div className="strategy-notes">
                    <div className="notes-title">Notes:</div>
                    <ul>
                      {strategy.notes.map((note, i) => (
                        <li key={i}>{note}</li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        <div className="opp-footer">
          <div className="opp-score">
            <div className="score-bar" style={{ width: `${opp.score}%` }} />
            <span className="score-label">Score: {opp.score.toFixed(0)}</span>
          </div>
          <span className="opp-rr">R:R {opp.risk_reward}</span>
        </div>
      </div>
    );
  };

  return (
    <div className="opportunities-page">
      <div className="page-header">
        <h1>Trading Opportunities</h1>
        <button
          className="btn btn-primary"
          onClick={fetchOpportunities}
          disabled={loading}
        >
          {loading ? 'Scanning...' : 'Rescan'}
        </button>
      </div>

      {error && <div className="error">{error}</div>}

      <div className="opportunities-split">
        {/* Short-term opportunities - Left */}
        <div className="opportunities-panel">
          <div className="panel-header">
            <h2 className="panel-title">Short-Term Opportunities</h2>
            <span className="badge badge-info">{shortTermOpps.length} signals</span>
          </div>
          <p className="panel-subtitle">Pre-market movers, RSI, Bollinger Bands, EMA crossovers, Volume</p>

          <div className="opportunities-list">
            {loading && shortTermOpps.length === 0 ? (
              <div className="loading">Scanning indicators...</div>
            ) : shortTermOpps.length === 0 ? (
              <div className="no-opportunities">
                <p>No short-term signals detected</p>
              </div>
            ) : (
              shortTermOpps.map((opp, index) => (
                <OpportunityCard key={`${opp.symbol}-${opp.signal_type}-${index}`} opp={opp} index={index} />
              ))
            )}
          </div>
        </div>

        {/* Long-term opportunities - Right */}
        <div className="opportunities-panel">
          <div className="panel-header">
            <h2 className="panel-title">Long-Term Opportunities</h2>
            <span className="badge badge-info">{longTermOpps.length} signals</span>
          </div>
          <p className="panel-subtitle">Golden/Death Cross, Trend direction, Support/Resistance</p>

          <div className="opportunities-list">
            {loading && longTermOpps.length === 0 ? (
              <div className="loading">Scanning trends...</div>
            ) : longTermOpps.length === 0 ? (
              <div className="no-opportunities">
                <p>No long-term signals detected</p>
              </div>
            ) : (
              longTermOpps.map((opp, index) => (
                <OpportunityCard key={`${opp.symbol}-${opp.signal_type}-${index}`} opp={opp} index={index} />
              ))
            )}
          </div>
        </div>
      </div>

      {selectedSymbol && (
        <ChartModal
          symbol={selectedSymbol}
          onClose={() => setSelectedSymbol(null)}
        />
      )}
    </div>
  );
}
