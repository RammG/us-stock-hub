import axios from 'axios';
import type {
  Stock,
  NewsItem,
  BlackSwanEvent,
  BrokerRecommendation,
  AnalystInfo,
  InvestmentOpportunity,
  Investment,
  PortfolioSummary,
  HistoricalData,
  PaperPortfolioSummary,
  PaperTrade,
  DailyPerformance,
} from '../types';

const api = axios.create({
  baseURL: '/api',
});

// Market Overview
export interface MarketIndex {
  symbol: string;
  name: string;
  current_price: number;
  price_change: number;
  price_change_pct: number;
}

export const getMarketOverview = async (): Promise<MarketIndex[]> => {
  const response = await api.get('/stocks/market-overview');
  return response.data;
};

// Stocks
export const getStocks = async (): Promise<Stock[]> => {
  const response = await api.get('/stocks');
  return response.data;
};

export const getAIStocks = async (): Promise<Stock[]> => {
  const response = await api.get('/stocks/ai');
  return response.data;
};

export const getStock = async (symbol: string): Promise<Stock> => {
  const response = await api.get(`/stocks/${symbol}`);
  return response.data;
};

export const getStockHistory = async (
  symbol: string,
  period = '1mo'
): Promise<{ data: HistoricalData[] }> => {
  const response = await api.get(`/stocks/${symbol}/history`, {
    params: { period },
  });
  return response.data;
};

export const getBrokerRatings = async (
  symbol: string
): Promise<{
  analyst_summary: AnalystInfo;
  recommendations: BrokerRecommendation[];
}> => {
  const response = await api.get(`/stocks/${symbol}/broker-ratings`);
  return response.data;
};

export interface EarningsEntry {
  symbol: string;
  earnings_date: string;
  trailing_eps: number | null;
  forward_eps: number | null;
}

export const getEarningsCalendar = async (): Promise<{ earnings: EarningsEntry[] }> => {
  const response = await api.get('/stocks/calendar/earnings');
  return response.data;
};

export interface ChartSignal {
  type: string;
  signal: 'bullish' | 'bearish' | 'neutral';
  title: string;
  description: string;
  value?: number;
}

export interface ChartPattern {
  type: string;
  signal: 'bullish' | 'bearish' | 'neutral';
  title: string;
  description: string;
}

export interface ChartAnalysis {
  symbol: string;
  current_price: number;
  overall_signal: 'bullish' | 'bearish' | 'neutral';
  summary: string;
  bullish_signals: number;
  bearish_signals: number;
  patterns: ChartPattern[];
  signals: ChartSignal[];
  support_levels: number[];
  resistance_levels: number[];
  indicators: {
    rsi: number | null;
    sma_20: number | null;
    sma_50: number | null;
    ema_10: number | null;
    bb_upper: number | null;
    bb_lower: number | null;
  };
  analyzed_at: string;
}

export const getChartAnalysis = async (symbol: string): Promise<ChartAnalysis> => {
  const response = await api.get(`/stocks/${symbol}/analysis`);
  return response.data;
};

// News
export const getPremarketNews = async (
  limit = 20
): Promise<{ news: NewsItem[] }> => {
  const response = await api.get('/news/premarket', { params: { limit } });
  return response.data;
};

export const getStockNews = async (
  symbol: string,
  limit = 10
): Promise<{ news: NewsItem[] }> => {
  const response = await api.get(`/news/stock/${symbol}`, { params: { limit } });
  return response.data;
};

export const getCorrelatedStockNews = async (
  symbol: string,
  limit = 20
): Promise<{ news: NewsItem[] }> => {
  const response = await api.get(`/news/stock/${symbol}/correlated`, { params: { limit } });
  return response.data;
};

export const getBlackSwanEvents = async (): Promise<{
  events: BlackSwanEvent[];
}> => {
  const response = await api.get('/news/black-swan');
  return response.data;
};

// Opportunities
export const getOpportunities = async (
  status?: string
): Promise<{ opportunities: InvestmentOpportunity[] }> => {
  const response = await api.get('/investments/opportunities', {
    params: status ? { status } : {},
  });
  return response.data;
};

export const generateOpportunities = async (): Promise<{
  opportunities: InvestmentOpportunity[];
}> => {
  const response = await api.get('/investments/opportunities/generate');
  return response.data;
};

export interface OptionStrategy {
  name: string;
  description: string;
  risk: string;
  reward: string;
}

export interface TradingStrategy {
  recommendation: string;
  position_type: string;
  confidence: 'high' | 'medium' | 'low';
  option_strategies: OptionStrategy[];
  entry_timing: string;
  notes: string[];
}

export interface ScannedOpportunity {
  symbol: string;
  name: string;
  current_price: number;
  signal_type: string;
  signal: 'bullish' | 'bearish' | 'neutral';
  description: string;
  score: number;
  timeframe: string;
  entry_price: number;
  target_price: number;
  stop_loss: number;
  risk_reward: number;
  indicators: Record<string, number>;
  detected_at: string;
  strategy?: TradingStrategy;
  premarket_change_pct?: number;
}

export const scanShortTermOpportunities = async (): Promise<{
  opportunities: ScannedOpportunity[];
}> => {
  const response = await api.get('/investments/opportunities/scan/short-term');
  return response.data;
};

export const scanLongTermOpportunities = async (): Promise<{
  opportunities: ScannedOpportunity[];
}> => {
  const response = await api.get('/investments/opportunities/scan/long-term');
  return response.data;
};

// Investments
export const getInvestments = async (
  status?: string
): Promise<{ investments: Investment[] }> => {
  const response = await api.get('/investments', {
    params: status ? { status } : {},
  });
  return response.data;
};

export const createInvestment = async (data: {
  opportunity_id: number;
  entry_date: string;
  entry_price: number;
  shares: number;
  notes?: string;
}): Promise<{ id: number }> => {
  const response = await api.post('/investments', data);
  return response.data;
};

export const closeInvestment = async (
  id: number,
  exitPrice: number
): Promise<{ realized_pnl: number }> => {
  const response = await api.put(`/investments/${id}/close`, null, {
    params: { exit_price: exitPrice },
  });
  return response.data;
};

export const getPortfolioSummary = async (): Promise<PortfolioSummary> => {
  const response = await api.get('/investments/summary');
  return response.data;
};

// Health check
export const healthCheck = async (): Promise<{ status: string }> => {
  const response = await api.get('/health');
  return response.data;
};

// Paper Trading
export const getPaperPortfolio = async (): Promise<PaperPortfolioSummary> => {
  const response = await api.get('/paper-trading/portfolio');
  return response.data;
};

export const buyStock = async (data: {
  symbol: string;
  quantity: number;
  price?: number;
  notes?: string;
}): Promise<{
  message: string;
  trade_id: number;
  total_cost: number;
  cash_remaining: number;
}> => {
  const response = await api.post('/paper-trading/buy/stock', data);
  return response.data;
};

export const sellStock = async (data: {
  symbol: string;
  quantity: number;
  price?: number;
  notes?: string;
}): Promise<{
  message: string;
  trade_id: number;
  total_proceeds: number;
  realized_pnl: number;
  cash_balance: number;
}> => {
  const response = await api.post('/paper-trading/sell/stock', data);
  return response.data;
};

export const buyOption = async (data: {
  symbol: string;
  option_type: 'call' | 'put';
  strike_price: number;
  expiry_date: string;
  contracts: number;
  premium: number;
  notes?: string;
}): Promise<{
  message: string;
  trade_id: number;
  total_cost: number;
  cash_remaining: number;
}> => {
  const response = await api.post('/paper-trading/buy/option', data);
  return response.data;
};

export const sellOption = async (data: {
  symbol: string;
  option_type: 'call' | 'put';
  strike_price: number;
  expiry_date: string;
  contracts: number;
  premium: number;
  notes?: string;
}): Promise<{
  message: string;
  trade_id: number;
  total_proceeds: number;
  realized_pnl: number;
  cash_balance: number;
}> => {
  const response = await api.post('/paper-trading/sell/option', data);
  return response.data;
};

export const getPaperTrades = async (
  limit = 50
): Promise<{ total: number; trades: PaperTrade[] }> => {
  const response = await api.get('/paper-trading/trades', { params: { limit } });
  return response.data;
};

export const getPaperPerformance = async (
  days = 30
): Promise<{ days: number; data: DailyPerformance[] }> => {
  const response = await api.get('/paper-trading/performance', { params: { days } });
  return response.data;
};

export const resetPaperPortfolio = async (): Promise<{
  message: string;
  cash_balance: number;
}> => {
  const response = await api.post('/paper-trading/reset');
  return response.data;
};
