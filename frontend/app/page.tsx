"use client";

import Link from "next/link";
import { motion, useReducedMotion } from "motion/react";
import { CircleDollarSign, Clock3, PackageCheck, TriangleAlert } from "lucide-react";
import { TrendChart } from "@/components/charts";
import { ErrorState, Kpi, LoadingState, PageHeader, ScopeBadge, StatusBadge } from "@/components/ui";
import { useApi } from "@/components/use-api";
import { brl, categoryLabel, num, pct, shortDate } from "@/lib/format";
import { latestPair, relativeChange, trendFromChange, weightedLateRate } from "@/lib/trends";

type Overview = {
  snapshot_label: string;
  insight: string;
  kpis: {
    orders: number;
    delivered_orders: number;
    gmv_brl: number;
    on_time_rate: number;
    late_rate: number;
    recent_on_time_rate: number;
    recent_orders: number;
  };
  monthly: { month: string; orders: number; late_rate: number; revenue: number }[];
  watch: { id: string; title: string; detail: string; week: string; severity?: string }[];
  restock_focus: { category: string; fill_rate: number; unmet_units: number; recent_weekly_demand: number }[];
};

export default function OverviewPage() {
  const { data, error, loading, reload } = useApi<Overview>("/api/overview");
  const reduce = useReducedMotion();

  if (loading) return <LoadingState />;
  if (error || !data) return <ErrorState message={error ?? "No overview payload"} onRetry={reload} />;

  const pair = latestPair(data.monthly);
  const previousLabel = pair
    ? new Date(`${pair.previous.month}-01T00:00:00`).toLocaleDateString("en-GB", { month: "short" })
    : "prior month";
  const onTimeTrend = pair
    ? trendFromChange(relativeChange(1 - pair.latest.late_rate, 1 - pair.previous.late_rate), {
        higherIsBetter: true,
        periodLabel: previousLabel,
      })
    : null;
  const lateTrend = pair
    ? trendFromChange(relativeChange(pair.latest.late_rate, pair.previous.late_rate), {
        higherIsBetter: false,
        periodLabel: previousLabel,
      })
    : null;
  const revenueTrend = pair
    ? trendFromChange(relativeChange(pair.latest.revenue, pair.previous.revenue), {
        higherIsBetter: true,
        periodLabel: previousLabel,
      })
    : null;
  const priorWindow = weightedLateRate(data.monthly, ["2018-03", "2018-04", "2018-05"]);
  const holdoutTrend =
    priorWindow === null
      ? null
      : trendFromChange(relativeChange(data.kpis.recent_on_time_rate, 1 - priorWindow), {
          higherIsBetter: true,
          periodLabel: "Mar–May",
        });

  const chart = data.monthly
    .filter((row) => row.month >= "2017-01")
    .map((row) => ({
      month: row.month.slice(2),
      late: Number((row.late_rate * 100).toFixed(1)),
      orders: row.orders,
    }));

  return (
    <div>
      <PageHeader kicker={data.snapshot_label} title="What needs attention" insight={data.insight} />

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Kpi
          index={0}
          label="On-time delivery"
          value={pct(data.kpis.on_time_rate)}
          hint={`${num(data.kpis.delivered_orders)} labeled deliveries`}
          icon={PackageCheck}
          tone="green"
          trend={onTimeTrend}
          scope="Historical"
        />
        <Kpi
          index={1}
          label="Jun–Aug on time"
          value={pct(data.kpis.recent_on_time_rate)}
          hint={`${num(data.kpis.recent_orders)} orders in the holdout window`}
          icon={Clock3}
          tone="blue"
          trend={holdoutTrend}
          scope="Holdout"
        />
        <Kpi
          index={2}
          label="Item GMV"
          value={brl(data.kpis.gmv_brl)}
          hint="Sum of item price, excluding freight"
          icon={CircleDollarSign}
          tone="teal"
          trend={revenueTrend}
          scope="Historical"
        />
        <Kpi
          index={3}
          label="Late rate"
          value={pct(data.kpis.late_rate)}
          hint="Delivered after the promised date"
          icon={TriangleAlert}
          tone="red"
          trend={lateTrend}
          scope="Historical"
        />
      </section>
      <p className="mt-2 text-xs text-muted">
        Trends compare August 2018 with July 2018, except June–August on time, which is compared with March–May. August runs through 26 Aug.
      </p>

      <section className="card mt-6 p-4 sm:p-5">
        <div className="mb-3 flex flex-wrap items-end justify-between gap-3">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="font-serif text-2xl">Late-delivery rate by purchase month</h2>
              <ScopeBadge scope="Historical" />
            </div>
            <p className="text-sm text-muted">The March 2018 spike is the clearest break in the series.</p>
          </div>
        </div>
        <TrendChart data={chart} x="month" valueSuffix="%" series={[{ key: "late", label: "Late rate", tone: "red" }]} />
      </section>

      <section className="mt-6 grid gap-4 lg:grid-cols-2">
        <div className="card p-5">
          <div className="mb-4 flex items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <h2 className="font-serif text-2xl">Restock review</h2>
              <ScopeBadge scope="Simulated" />
            </div>
            <Link href="/restock" className="text-sm text-accent">Open restock</Link>
          </div>
          <ul className="space-y-3">
            {data.restock_focus.map((row) => (
              <li key={row.category} className="flex items-start justify-between gap-4 border-t border-line pt-3 first:border-t-0 first:pt-0">
                <div>
                  <p className="font-medium">{categoryLabel(row.category)}</p>
                  <p className="text-sm text-muted">{num(row.recent_weekly_demand, 0)} units in a recent week</p>
                </div>
                <StatusBadge label={`${pct(row.fill_rate)} filled`} tone={row.fill_rate < 0.95 ? "amber" : "green"} />
              </li>
            ))}
          </ul>
        </div>
        <div className="card p-5">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="font-serif text-2xl">Watchlist</h2>
            <Link href="/watch" className="text-sm text-accent">Open watchlist</Link>
          </div>
          <ul className="space-y-3">
            {data.watch.map((row, index) => (
              <motion.li
                key={row.id}
                className="border-t border-line pt-3 first:border-t-0 first:pt-0"
                initial={reduce ? false : { opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
                transition={reduce ? { duration: 0 } : { duration: 0.22, delay: index * 0.04 }}
              >
                <div className="flex items-start justify-between gap-3">
                  <p className="font-medium">{row.title}</p>
                  {row.severity ? (
                    <StatusBadge label={row.severity === "high" ? "Critical" : "Warning"} tone={row.severity === "high" ? "red" : "amber"} />
                  ) : null}
                </div>
                <p className="text-sm text-muted">{shortDate(row.week)} · {row.detail.replace(/\d{4}-\d{2}-\d{2}/g, (value) => shortDate(value))}</p>
              </motion.li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}
