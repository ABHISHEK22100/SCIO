export type MonthlyPoint = {
  month: string;
  orders: number;
  late_rate: number;
  revenue: number;
};

export type Trend = {
  label: string;
  direction: "up" | "down" | "flat";
  tone: "good" | "bad" | "neutral";
};

export function weightedLateRate(monthly: MonthlyPoint[], months: string[]): number | null {
  const rows = monthly.filter((row) => months.includes(row.month) && row.orders > 0);
  const orders = rows.reduce((sum, row) => sum + row.orders, 0);
  if (!orders) return null;
  const late = rows.reduce((sum, row) => sum + row.orders * row.late_rate, 0);
  return late / orders;
}

export function latestPair(monthly: MonthlyPoint[]): { latest: MonthlyPoint; previous: MonthlyPoint } | null {
  const usable = monthly.filter((row) => row.orders >= 200);
  if (usable.length < 2) return null;
  return { latest: usable[usable.length - 1], previous: usable[usable.length - 2] };
}

export function relativeChange(latest: number, previous: number): number | null {
  if (!Number.isFinite(latest) || !Number.isFinite(previous) || previous === 0) return null;
  return (latest - previous) / Math.abs(previous);
}

export function trendFromChange(
  change: number | null,
  options: { higherIsBetter: boolean; periodLabel: string },
): Trend | null {
  if (change === null) return null;
  const direction = Math.abs(change) < 0.005 ? "flat" : change > 0 ? "up" : "down";
  const improved = options.higherIsBetter ? change > 0 : change < 0;
  const tone = direction === "flat" ? "neutral" : improved ? "good" : "bad";
  const pct = `${change > 0 ? "+" : ""}${(change * 100).toFixed(1)}%`;
  return {
    label: `${pct} vs ${options.periodLabel}`,
    direction,
    tone,
  };
}
