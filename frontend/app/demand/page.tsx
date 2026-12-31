"use client";

import { useMemo, useState } from "react";
import { Activity, ChartNoAxesCombined, Sigma } from "lucide-react";
import { TrendChart } from "@/components/charts";
import { Tabs } from "@/components/tabs";
import { ErrorState, Kpi, LoadingState, PageHeader, ScopeBadge } from "@/components/ui";
import { useApi } from "@/components/use-api";
import { categoryLabel, modelLabel, num, pct, shortDate } from "@/lib/format";

type HoldoutRow = {
  week: string;
  units: number;
  selected_forecast: number;
  holt: number;
  moving_average_4: number;
  moving_average_8: number;
  seasonal_naive: number;
  forecast: number;
};

type DemandResponse = {
  category: string;
  categories: string[];
  as_of: string;
  metrics: Record<string, { wape?: number; mae?: number } | string | number> & {
    selected: string;
    holdout_start: string;
    holdout_end: string;
  };
  history: { week: string; units: number }[];
  holdout: HoldoutRow[];
  forward: { week: string; forecast: number }[];
};

const MODEL_ORDER = ["holt", "moving_average_8", "moving_average_4", "xgboost", "seasonal_naive"];
const TABS = [
  { id: "forecast", label: "Forecast" },
  { id: "compare", label: "Actual vs Predicted" },
  { id: "models", label: "Model Comparison" },
];

export default function DemandPage() {
  const [category, setCategory] = useState("Health Beauty");
  const [tab, setTab] = useState("forecast");
  const path = `/api/demand?category=${encodeURIComponent(category)}`;
  const { data, error, loading, reload } = useApi<DemandResponse>(path);

  const forecastChart = useMemo(() => {
    if (!data) return [];
    const recent = data.history.slice(-26);
    const history = recent.map((row) => ({
      week: shortDate(row.week),
      actual: row.units,
      forecast: null as number | null,
    }));
    const last = recent[recent.length - 1];
    const forward = data.forward.map((row) => ({
      week: shortDate(row.week),
      actual: null as number | null,
      forecast: row.forecast,
    }));
    if (last && history.length) {
      history[history.length - 1] = { ...history[history.length - 1], forecast: last.units };
    }
    return [...history, ...forward];
  }, [data]);

  const holdoutChart = useMemo(() => {
    if (!data) return [];
    return data.holdout.map((row) => ({
      week: shortDate(row.week),
      actual: row.units,
      predicted: row.selected_forecast,
      seasonal: row.seasonal_naive,
    }));
  }, [data]);

  if (loading && !data) return <LoadingState label="Loading category demand" />;
  if (error || !data) return <ErrorState message={error ?? "No demand payload"} onRetry={reload} />;

  const selected = data.metrics.selected;
  const selectedMetrics = data.metrics[selected] as { wape: number; mae: number };
  const nextFour = data.forward.slice(0, 4).reduce((sum, row) => sum + row.forecast, 0);

  return (
    <div>
      <PageHeader
        kicker={`Complete weeks through ${data.as_of}`}
        title="Category demand"
        insight={`${categoryLabel(data.category)} is projected at ${num(nextFour)} units over the next four weeks. The ${modelLabel(selected)} forecast had the lowest holdout error, ${pct(selectedMetrics.wape)} WAPE.`}
      />

      <div className="mb-4 flex flex-wrap items-center gap-3">
        <label className="text-sm text-muted" htmlFor="category">Category</label>
        <select
          id="category"
          value={category}
          onChange={(event) => setCategory(event.target.value)}
          className="rounded-full border border-line bg-surface px-3 py-2 text-sm"
        >
          {data.categories.map((item) => (
            <option key={item} value={item}>{categoryLabel(item)}</option>
          ))}
        </select>
      </div>

      <Tabs tabs={TABS} value={tab} onChange={setTab} />

      <section className="grid gap-3 sm:grid-cols-3">
        <Kpi label="Selected model" value={modelLabel(selected)} hint="Chosen by holdout WAPE" icon={ChartNoAxesCombined} tone="blue" scope="Holdout" />
        <Kpi label="Holdout WAPE" value={pct(selectedMetrics.wape)} hint={`${data.metrics.holdout_start} to ${data.metrics.holdout_end}`} icon={Sigma} tone="blue" scope="Holdout" index={1} />
        <Kpi label="Holdout MAE" value={num(selectedMetrics.mae, 1)} hint="Units per category-week" icon={Activity} tone="blue" scope="Holdout" index={2} />
      </section>

      {tab === "forecast" ? (
        <section className="card mt-6 p-4 sm:p-5">
          <div className="mb-3 flex flex-wrap items-center gap-2">
            <h2 className="font-serif text-2xl">Recent actuals and the next eight weeks</h2>
            <ScopeBadge scope="Historical" />
            <ScopeBadge scope="Forecast" />
          </div>
          <p className="mb-3 text-sm text-muted">The solid line is observed units. The dashed line starts at the last observed week and then shows the selected model’s forward forecast.</p>
          <TrendChart
            data={forecastChart}
            x="week"
            series={[
              { key: "actual", label: "Actual units", tone: "ink" },
              { key: "forecast", label: "Forward forecast", tone: "blue", dashed: true },
            ]}
          />
          <ul className="mt-4 grid gap-2 sm:grid-cols-2">
            {data.forward.map((row) => (
              <li key={row.week} className="flex items-center justify-between border-t border-line pt-2 text-sm">
                <span className="text-muted">{shortDate(row.week)}</span>
                <span>{num(row.forecast, 0)} units</span>
              </li>
            ))}
          </ul>
        </section>
      ) : null}

      {tab === "compare" ? (
        <section className="card mt-6 p-4 sm:p-5">
          <div className="mb-3 flex flex-wrap items-center gap-2">
            <h2 className="font-serif text-2xl">Holdout actuals against the selected forecast</h2>
            <ScopeBadge scope="Holdout" />
          </div>
          <p className="mb-3 text-sm text-muted">These eight weeks were not used to choose the model.</p>
          <TrendChart
            data={holdoutChart}
            x="week"
            series={[
              { key: "actual", label: "Actual units", tone: "ink" },
              { key: "predicted", label: "Selected forecast", tone: "blue", dashed: true },
              { key: "seasonal", label: "Seasonal naive", tone: "amber", dashed: true },
            ]}
          />
        </section>
      ) : null}

      {tab === "models" ? (
        <section className="card mt-6 overflow-x-auto">
          <div className="flex flex-wrap items-center gap-2 px-4 pt-4">
            <h2 className="font-serif text-2xl">Holdout model comparison</h2>
            <ScopeBadge scope="Holdout" />
          </div>
          <table className="mt-3 w-full text-left text-sm">
            <thead className="text-muted">
              <tr className="border-b border-line">
                <th className="px-4 py-3 font-medium">Model</th>
                <th className="px-4 py-3 font-medium">WAPE</th>
                <th className="px-4 py-3 font-medium">MAE</th>
              </tr>
            </thead>
            <tbody>
              {MODEL_ORDER.map((name) => {
                const row = data.metrics[name] as { wape: number; mae: number };
                return (
                  <tr key={name} className="border-b border-line last:border-0">
                    <td className="px-4 py-3">{modelLabel(name)}{name === selected ? " · selected" : ""}</td>
                    <td className="px-4 py-3">{pct(row.wape)}</td>
                    <td className="px-4 py-3">{num(row.mae, 1)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </section>
      ) : null}
    </div>
  );
}
