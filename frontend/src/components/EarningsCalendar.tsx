import { useState, useEffect } from 'react';
import { getEarningsCalendar, EarningsEntry } from '../services/api';
import './EarningsCalendar.css';

export default function EarningsCalendar() {
  const [earnings, setEarnings] = useState<EarningsEntry[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const data = await getEarningsCalendar();
        setEarnings(data.earnings);
      } catch (err) {
        console.error('Failed to fetch earnings calendar:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  const getDaysUntil = (dateStr: string) => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const earningsDate = new Date(dateStr);
    earningsDate.setHours(0, 0, 0, 0);
    const diffTime = earningsDate.getTime() - today.getTime();
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    return diffDays;
  };

  const getUrgencyClass = (dateStr: string) => {
    const days = getDaysUntil(dateStr);
    if (days <= 0) return 'today';
    if (days <= 7) return 'soon';
    if (days <= 14) return 'upcoming';
    return '';
  };

  if (loading) {
    return (
      <div className="earnings-calendar">
        <div className="earnings-loading">Loading earnings calendar...</div>
      </div>
    );
  }

  if (earnings.length === 0) {
    return (
      <div className="earnings-calendar">
        <div className="no-earnings">No upcoming earnings data available</div>
      </div>
    );
  }

  // Show only next 10 earnings
  const upcomingEarnings = earnings.slice(0, 10);

  return (
    <div className="earnings-calendar">
      <div className="earnings-list">
        {upcomingEarnings.map((entry) => {
          const daysUntil = getDaysUntil(entry.earnings_date);
          return (
            <div
              key={entry.symbol}
              className={`earnings-item ${getUrgencyClass(entry.earnings_date)}`}
            >
              <div className="earnings-symbol">{entry.symbol}</div>
              <div className="earnings-date">
                <span className="date">{formatDate(entry.earnings_date)}</span>
                <span className="days-until">
                  {daysUntil === 0
                    ? 'Today'
                    : daysUntil < 0
                    ? 'Passed'
                    : `${daysUntil}d`}
                </span>
              </div>
              {entry.forward_eps && (
                <div className="earnings-eps">
                  Est: ${entry.forward_eps.toFixed(2)}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
