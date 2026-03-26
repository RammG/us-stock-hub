# US Stock Hub

A comprehensive stock market dashboard with real-time data, technical analysis, paper trading, and more.

## Features

- **Market Overview**: Major indices (S&P 500, NASDAQ, DOW, VIX)
- **Stock Tracking**: AI stocks and retail stocks with real-time prices
- **Watchlist**: Add/remove stocks with localStorage persistence
- **Technical Analysis**: RSI, Bollinger Bands, SMA/EMA, pattern detection (Flag, Cup & Handle, Double Top/Bottom)
- **Paper Trading**: Practice trading stocks and options with virtual money
- **Portfolio Analytics**: Track performance with charts and CSV export
- **Price Alerts**: Set price alerts with browser notifications
- **News Feed**: Stock-specific news with price impact correlation
- **Earnings Calendar**: Upcoming earnings dates
- **Sector Heatmap**: Visual sector performance
- **Stock Comparison**: Compare multiple stocks on charts

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy (async), yfinance, aiosqlite
- **Frontend**: React, TypeScript, Vite, Recharts, TradingView widgets

## Prerequisites

- Python 3.9+
- Node.js 18+ and npm

## Getting Started

### 1. Start Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend health check: http://localhost:8000/api/health

### 2. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: http://localhost:3000

## Notes

- The frontend proxies `/api` requests to `http://localhost:8000` in development
- Keep both backend and frontend terminals running while using the app
- Watchlist and price alerts are stored in browser localStorage
