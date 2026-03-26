import { useState, useEffect, useCallback } from 'react';

const ALERTS_KEY = 'stock_hub_price_alerts';

export interface PriceAlert {
  id: string;
  symbol: string;
  targetPrice: number;
  direction: 'above' | 'below';
  createdAt: string;
  triggered: boolean;
}

export function usePriceAlerts() {
  const [alerts, setAlerts] = useState<PriceAlert[]>(() => {
    const saved = localStorage.getItem(ALERTS_KEY);
    return saved ? JSON.parse(saved) : [];
  });

  useEffect(() => {
    localStorage.setItem(ALERTS_KEY, JSON.stringify(alerts));
  }, [alerts]);

  const addAlert = useCallback((
    symbol: string,
    targetPrice: number,
    direction: 'above' | 'below'
  ) => {
    const newAlert: PriceAlert = {
      id: `${symbol}-${Date.now()}`,
      symbol,
      targetPrice,
      direction,
      createdAt: new Date().toISOString(),
      triggered: false,
    };
    setAlerts((prev) => [...prev, newAlert]);

    // Request notification permission
    if ('Notification' in window && Notification.permission === 'default') {
      Notification.requestPermission();
    }

    return newAlert;
  }, []);

  const removeAlert = useCallback((id: string) => {
    setAlerts((prev) => prev.filter((a) => a.id !== id));
  }, []);

  const checkAlerts = useCallback((
    prices: Record<string, number>
  ): PriceAlert[] => {
    const triggeredAlerts: PriceAlert[] = [];

    setAlerts((prev) => {
      return prev.map((alert) => {
        if (alert.triggered) return alert;

        const currentPrice = prices[alert.symbol];
        if (currentPrice === undefined) return alert;

        const shouldTrigger =
          (alert.direction === 'above' && currentPrice >= alert.targetPrice) ||
          (alert.direction === 'below' && currentPrice <= alert.targetPrice);

        if (shouldTrigger) {
          triggeredAlerts.push(alert);

          // Send browser notification
          if ('Notification' in window && Notification.permission === 'granted') {
            new Notification(`Price Alert: ${alert.symbol}`, {
              body: `${alert.symbol} is now $${currentPrice.toFixed(2)} (target: ${alert.direction} $${alert.targetPrice})`,
              icon: '/vite.svg',
            });
          }

          return { ...alert, triggered: true };
        }

        return alert;
      });
    });

    return triggeredAlerts;
  }, []);

  const getAlertsForSymbol = useCallback(
    (symbol: string) => alerts.filter((a) => a.symbol === symbol && !a.triggered),
    [alerts]
  );

  const activeAlerts = alerts.filter((a) => !a.triggered);

  return {
    alerts,
    activeAlerts,
    addAlert,
    removeAlert,
    checkAlerts,
    getAlertsForSymbol,
  };
}
