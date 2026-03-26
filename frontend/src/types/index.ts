export interface Stock {
  symbol: string;
  name: string;
  current_price: number | null;
  previous_close: number | null;
  volume: number | null;
  avg_volume: number | null;
  market_cap: number | null;
  price_change: number | null;
  price_change_pct: number | null;
  sector: string;
}

export interface PriceImpact {
  price_change: number;
  price_change_pct: number;
  direction: 'up' | 'down';
  impact_level: 'normal' | 'significant' | 'high';
  reference_date: string;
  next_date: string;
}

export interface NewsItem {
  title: string;
  summary: string | null;
  source: string | null;
  url: string | null;
  published_at: string | null;
  stock_symbol?: string;
  is_black_swan?: boolean;
  black_swan_type?: string;
  price_impact?: PriceImpact | null;
}

export interface BlackSwanEvent {
  type: string;
  symbol: string;
  severity: number;
  description: string;
  detected_at: string;
  volume_ratio?: number;
  price_change_pct?: number;
  direction?: string;
}

export interface BrokerRecommendation {
  firm: string;
  rating: string;
  previous_rating: string | null;
  target_price: number | null;
  date: string;
}

export interface AnalystInfo {
  symbol: string;
  target_mean_price: number | null;
  target_high_price: number | null;
  target_low_price: number | null;
  recommendation_key: string | null;
  number_of_analyst_opinions: number | null;
}

export interface InvestmentOpportunity {
  id: number;
  stock_id: number;
  stock_symbol: string | null;
  opportunity_type: string;
  description: string | null;
  entry_price: number | null;
  target_price: number | null;
  stop_loss: number | null;
  score: number | null;
  status: string;
  created_at: string;
}

export interface Investment {
  id: number;
  opportunity_id: number;
  stock_symbol: string | null;
  entry_date: string;
  entry_price: number;
  shares: number;
  current_price: number | null;
  exit_date: string | null;
  exit_price: number | null;
  realized_pnl: number | null;
  unrealized_pnl: number | null;
  pnl_percentage: number | null;
  status: string;
  notes: string | null;
}

export interface PortfolioSummary {
  total_invested: number;
  total_current_value: number;
  total_realized_pnl: number;
  total_unrealized_pnl: number;
  total_pnl_percentage: number;
  active_investments: number;
  closed_investments: number;
}

export interface HistoricalData {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

// Paper Trading Types
export interface PaperPosition {
  id: number;
  symbol: string;
  position_type: 'stock' | 'call' | 'put';
  quantity: number;
  avg_cost: number;
  current_price: number;
  market_value: number;
  cost_basis: number;
  unrealized_pnl: number;
  pnl_pct: number;
  strike_price?: number | null;
  expiry_date?: string | null;
}

export interface PaperPortfolioSummary {
  portfolio_id: number;
  initial_balance: number;
  cash_balance: number;
  positions_value: number;
  total_value: number;
  total_pnl: number;
  total_pnl_pct: number;
  realized_pnl: number;
  unrealized_pnl: number;
  positions: PaperPosition[];
  positions_count: number;
}

export interface PaperTrade {
  id: number;
  symbol: string;
  trade_type: 'buy' | 'sell';
  position_type: 'stock' | 'call' | 'put';
  quantity: number;
  price: number;
  total_amount: number;
  strike_price?: number | null;
  expiry_date?: string | null;
  realized_pnl?: number | null;
  notes?: string | null;
  trade_date: string;
}

export interface DailyPerformance {
  date: string;
  cash_balance: number;
  positions_value: number;
  total_value: number;
  daily_pnl: number;
  daily_pnl_pct: number;
}
