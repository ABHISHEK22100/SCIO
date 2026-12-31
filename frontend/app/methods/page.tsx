"use client";

import { ErrorState, LoadingState, PageHeader, ScopeBadge } from "@/components/ui";
import { useApi } from "@/components/use-api";
import { modelLabel, pct } from "@/lib/format";

type MethodsPayload = {
  methods: {
    summary: string;
    author: string;
    data: { name: string; license: string; orders: number };
    limits: string[];
  };
  metrics: {
    demand: Record<string, { wape: number; mae: number } | string | number> & { selected: string };
    delivery: {
      validation: { models: Record<string, { roc_auc: number; pr_auc: number }> };
      test: { selected: string; late_rate: number; models: Record<string, { roc_auc: number; pr_auc: number; precision: number; recall: number }> };
    };
    restock: { fill_rate: number; naive_fill_rate: number; avg_on_hand: number; naive_avg_on_hand: number };
  };
  selected_delay_model: string;
  monthly_test_ranking: { month: string; late_rate: number; median_promise_days: number; selected_roc_auc: number; promise_rule_roc_auc: number }[];
  delivery_features: { name: string; label: string }[];
};

export default function MethodsPage() {
  const { data, error, loading, reload } = useApi<MethodsPayload>("/api/methods");
  if (loading) return <LoadingState label="Loading methods" />;
  if (error || !data) return <ErrorState message={error ?? "No methods payload"} onRetry={reload} />;

  const demandSelected = data.metrics.demand.selected;
  const demandRow = data.metrics.demand[demandSelected] as { wape: number };
  const delay = data.metrics.delivery.test.models[data.selected_delay_model];
  const delayValid = data.metrics.delivery.validation.models[data.selected_delay_model];

  return (
    <div>
      <PageHeader kicker="Model card" title="How the numbers were made" insight={data.methods.summary} />

      <section className="grid gap-3 md:grid-cols-3">
        <article className="card p-5">
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs uppercase tracking-[0.14em] text-blue">Demand</p>
            <ScopeBadge scope="Holdout" />
          </div>
          <p className="mt-2 font-serif text-2xl">{modelLabel(demandSelected)}</p>
          <p className="mt-2 text-sm text-muted">Holdout WAPE {pct(demandRow.wape)}. Compared with seasonal naive, moving averages, and XGBoost.</p>
        </article>
        <article className="card p-5">
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs uppercase tracking-[0.14em] text-red">Delivery delay</p>
            <ScopeBadge scope="Holdout" />
          </div>
          <p className="mt-2 font-serif text-2xl">{modelLabel(data.selected_delay_model)}</p>
          <p className="mt-2 text-sm text-muted">May validation ROC-AUC {delayValid.roc_auc.toFixed(2)}. June–August ROC-AUC {delay.roc_auc.toFixed(2)}.</p>
        </article>
        <article className="card p-5">
          <div className="flex items-center justify-between gap-2">
            <p className="text-xs uppercase tracking-[0.14em] text-amber">Restock backtest</p>
            <ScopeBadge scope="Simulated" />
          </div>
          <p className="mt-2 font-serif text-2xl">{pct(data.metrics.restock.fill_rate)} filled</p>
          <p className="mt-2 text-sm text-muted">Naive rule filled {pct(data.metrics.restock.naive_fill_rate)} with higher average stock.</p>
        </article>
      </section>

      <section className="card mt-6 overflow-x-auto">
        <div className="px-4 pt-4">
          <h2 className="font-serif text-2xl">Delay ranking by holdout month</h2>
          <p className="text-sm text-muted">August is the month where a shorter promise became the stronger signal.</p>
        </div>
        <table className="mt-3 w-full text-left text-sm">
          <thead className="text-muted">
            <tr className="border-b border-line">
              <th className="px-4 py-3 font-medium">Month</th>
              <th className="px-4 py-3 font-medium">Late rate</th>
              <th className="px-4 py-3 font-medium">Median promise</th>
              <th className="px-4 py-3 font-medium">Selected model</th>
              <th className="px-4 py-3 font-medium">Promise rule</th>
            </tr>
          </thead>
          <tbody>
            {data.monthly_test_ranking.map((row) => (
              <tr key={row.month} className="border-b border-line last:border-0">
                <td className="px-4 py-3">{row.month}</td>
                <td className="px-4 py-3">{pct(row.late_rate)}</td>
                <td className="px-4 py-3">{row.median_promise_days.toFixed(0)} days</td>
                <td className="px-4 py-3">{row.selected_roc_auc.toFixed(2)}</td>
                <td className="px-4 py-3">{row.promise_rule_roc_auc.toFixed(2)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      <section className="card mt-6 p-5">
        <h2 className="font-serif text-2xl">Checkout features</h2>
        <ul className="mt-3 grid gap-2 sm:grid-cols-2">
          {data.delivery_features.map((feature) => (
            <li key={feature.name} className="text-sm text-muted">{feature.label}</li>
          ))}
        </ul>
      </section>

      <section className="card mt-6 p-5">
        <h2 className="font-serif text-2xl">Limits</h2>
        <ul className="mt-3 space-y-2 text-sm leading-6 text-muted">
          {data.methods.limits.map((limit) => (
            <li key={limit}>{limit}</li>
          ))}
        </ul>
        <p className="mt-4 text-sm text-muted">
          Data: {data.methods.data.name}, {data.methods.data.license}. Built by {data.methods.author}.
        </p>
      </section>
    </div>
  );
}
