import type { Stock } from '../types';
import './SectorHeatmap.css';

interface Props {
  stocks: Stock[];
}

interface SectorData {
  name: string;
  avgChange: number;
  stockCount: number;
}

export default function SectorHeatmap({ stocks }: Props) {
  // Group stocks by sector and calculate average change
  const sectorMap = stocks.reduce((acc, stock) => {
    const sector = stock.sector || 'Other';
    if (!acc[sector]) {
      acc[sector] = { totalChange: 0, count: 0 };
    }
    acc[sector].totalChange += stock.price_change_pct || 0;
    acc[sector].count += 1;
    return acc;
  }, {} as Record<string, { totalChange: number; count: number }>);

  const sectors: SectorData[] = Object.entries(sectorMap)
    .map(([name, data]) => ({
      name,
      avgChange: data.totalChange / data.count,
      stockCount: data.count,
    }))
    .sort((a, b) => b.avgChange - a.avgChange);

  if (sectors.length === 0) {
    return null;
  }

  const getHeatColor = (change: number): string => {
    if (change >= 3) return '#166534';
    if (change >= 2) return '#22c55e';
    if (change >= 1) return '#4ade80';
    if (change >= 0.5) return '#86efac';
    if (change >= 0) return '#bbf7d0';
    if (change >= -0.5) return '#fecaca';
    if (change >= -1) return '#fca5a5';
    if (change >= -2) return '#f87171';
    if (change >= -3) return '#ef4444';
    return '#991b1b';
  };

  const getTextColor = (change: number): string => {
    if (Math.abs(change) >= 2) return 'white';
    return 'var(--text-primary)';
  };

  return (
    <div className="sector-heatmap">
      <div className="heatmap-grid">
        {sectors.map((sector) => (
          <div
            key={sector.name}
            className="heatmap-cell"
            style={{
              backgroundColor: getHeatColor(sector.avgChange),
              color: getTextColor(sector.avgChange),
            }}
          >
            <span className="sector-name">{sector.name}</span>
            <span className="sector-change">
              {sector.avgChange >= 0 ? '+' : ''}
              {sector.avgChange.toFixed(2)}%
            </span>
            <span className="sector-count">{sector.stockCount} stocks</span>
          </div>
        ))}
      </div>
    </div>
  );
}
