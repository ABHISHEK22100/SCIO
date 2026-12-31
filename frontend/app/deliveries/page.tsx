"use client";

import { useEffect, useMemo, useState } from "react";
import { Gauge, ShieldAlert, Timer } from "lucide-react";
import { Modal } from "@/components/modal";
import { Tabs } from "@/components/tabs";
import { EmptyState, ErrorState, Kpi, LoadingState, PageHeader, ScopeBadge, StatusBadge } from "@/components/ui";
import { useApi } from "@/components/use-api";
import { apiGet } from "@/lib/api";
import { categoryLabel, modelLabel, pct, stateName } from "@/lib/format";

type Order = {
  order_id: string;
  purchased_at: string;
  customer_state: string;
  seller_state: string;
  category: string;
  promised_days: number;
  distance_km: number | null;
  late_probability: number;
  flagged: boolean;
  actual_late: boolean;
  reasons: { text: string }[];
};

type ListResponse = {
  total: number;
  threshold: number;
  selected_model: string;
  states: string[];
  categories: string[];
  monthly_test_ranking: { month: string; late_rate: number; selected_roc_auc: number; promise_rule_roc_auc: number; median_promise_days: number }[];
  metrics: {
    validation: { models: Record<string, { roc_auc: number; pr_auc: number }> };
    test: { late_rate: number; models: Record<string, { roc_auc: number; pr_auc: number; precision: number; recall: number }> };
  };
  orders: Order[];
};

type Detail = Order & {
  contributions: { label: string; value: number | null; contribution: number }[];
};

const TABS = [
  { id: "all", label: "All" },
  { id: "risk", label: "High Risk" },
  { id: "late", label: "Late" },
  { id: "model", label: "Model Performance" },
];

export default function DeliveriesPage() {
  const [tab, setTab] = useState("all");
  const [state, setState] = useState("");
  const [category, setCategory] = useState("");
  const [selected, setSelected] = useState<Detail | null>(null);
  const [detailError, setDetailError] = useState<string | null>(null);
  const [lateOrders, setLateOrders] = useState<Order[] | null>(null);
  const [lateError, setLateError] = useState<string | null>(null);
  const [lateLoading, setLateLoading] = useState(false);

  const path = useMemo(() => {
    const params = new URLSearchParams({ limit: "40" });
    if (state) params.set("state", state);
    if (category) params.set("category", category);
    if (tab === "risk") params.set("flagged_only", "true");
    return `/api/deliveries?${params.toString()}`;
  }, [state, category, tab]);

  const { data, error, loading, reload } = useApi<ListResponse>(tab === "late" || tab === "model" ? "/api/deliveries?limit=1" : path);

  useEffect(() => {
    if (tab !== "late") return;
    let cancelled = false;
    async function loadLate() {
      setLateLoading(true);
      setLateError(null);
      try {
        const params = new URLSearchParams({ limit: "100", offset: "0" });
        if (state) params.set("state", state);
        if (category) params.set("category", category);
        const first = await apiGet<ListResponse>(`/api/deliveries?${params.toString()}`);
        const pages = Math.ceil(first.total / 100);
        const rest = await Promise.all(
          Array.from({ length: Math.max(0, pages - 1) }, (_, index) => {
            const next = new URLSearchParams(params);
            next.set("offset", String((index + 1) * 100));
            return apiGet<ListResponse>(`/api/deliveries?${next.toString()}`);
          }),
        );
        const orders = [first, ...rest].flatMap((page) => page.orders).filter((order) => order.actual_late);
        if (!cancelled) setLateOrders(orders);
      } catch (err) {
        if (!cancelled) setLateError(err instanceof Error ? err.message : "Could not load late orders");
      } finally {
        if (!cancelled) setLateLoading(false);
      }
    }
    loadLate();
    return () => {
      cancelled = true;
    };
  }, [tab, state, category]);

  async function openOrder(orderId: string) {
    setDetailError(null);
    try {
      const detail = await apiGet<Detail>(`/api/deliveries/${orderId}`);
      setSelected(detail);
    } catch (err) {
      setDetailError(err instanceof Error ? err.message : "Could not open order");
    }
  }

  if (loading && !data) return <LoadingState label="Scoring the review queue" />;
  if (error || !data) return <ErrorState message={error ?? "No delivery payload"} onRetry={reload} />;

  const test = data.metrics.test.models[data.selected_model];
  const validation = data.metrics.validation.models[data.selected_model];
  const august = data.monthly_test_ranking.find((row) => row.month === "2018-08");
  const list = tab === "late" ? lateOrders ?? [] : data.orders;

  return (
    <div>
      <PageHeader
        kicker="June–August 2018 holdout"
        title="Which orders ran late"
        insight={`The review queue ranks holdout orders by the model chosen on May data. Validation ROC-AUC was ${validation.roc_auc.toFixed(2)}. On the later holdout it was ${test.roc_auc.toFixed(2)}${august ? `, and August ranking fell to ${august.selected_roc_auc.toFixed(2)} after promised windows shortened to a median ${august.median_promise_days.toFixed(0)} days` : ""}.`}
      />

      <Tabs tabs={TABS} value={tab} onChange={setTab} />

      <section className="grid gap-3 sm:grid-cols-3">
        <Kpi label="Selected model" value={modelLabel(data.selected_model)} hint="Highest May validation PR-AUC" icon={Gauge} tone="blue" scope="Holdout" />
        <Kpi label="Holdout late rate" value={pct(data.metrics.test.late_rate)} hint="June through August purchases" icon={Timer} tone="red" scope="Holdout" index={1} />
        <Kpi label="Holdout precision" value={pct(test.precision)} hint={`Recall ${pct(test.recall)} at the May threshold`} icon={ShieldAlert} tone="amber" scope="Holdout" index={2} />
      </section>

      {tab !== "model" ? (
        <div className="mt-5 flex flex-wrap gap-3">
          <select value={state} onChange={(event) => setState(event.target.value)} className="rounded-full border border-line bg-surface px-3 py-2 text-sm" aria-label="Filter by state">
            <option value="">All states</option>
            {data.states.map((item) => (
              <option key={item} value={item}>{stateName(item)}</option>
            ))}
          </select>
          <select value={category} onChange={(event) => setCategory(event.target.value)} className="rounded-full border border-line bg-surface px-3 py-2 text-sm" aria-label="Filter by category">
            <option value="">All categories</option>
            {data.categories.map((item) => (
              <option key={item} value={item}>{categoryLabel(item)}</option>
            ))}
          </select>
        </div>
      ) : null}

      {tab === "risk" ? (
        <p className="mt-3 text-sm text-muted">
          High risk means the late-delivery score is at or above the May threshold of {pct(data.threshold)}. Every order currently in this review queue meets that cut.
        </p>
      ) : null}
      {tab === "late" ? (
        <p className="mt-3 text-sm text-muted">Late means the order was delivered after the promised calendar date. These outcomes are known only because the holdout has already closed.</p>
      ) : null}

      {tab === "model" ? (
        <section className="card mt-6 overflow-x-auto">
          <div className="flex flex-wrap items-center gap-2 px-4 pt-4">
            <h2 className="font-serif text-2xl">Holdout ranking by month</h2>
            <ScopeBadge scope="Holdout" />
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
      ) : (
        <section className="card mt-4 overflow-hidden">
          {tab === "late" && lateLoading ? <p className="px-4 py-6 text-sm text-muted" role="status">Finding late holdout orders…</p> : null}
          {tab === "late" && lateError ? <div className="p-4"><ErrorState message={lateError} /></div> : null}
          {detailError ? <p className="px-4 pt-3 text-sm text-red">{detailError}</p> : null}
          {!(tab === "late" && (lateLoading || lateError)) && list.length === 0 ? (
            <div className="p-4">
              <EmptyState title="No orders match these filters" detail="Clear the state or category filter to return to the review queue." />
            </div>
          ) : null}
          {!(tab === "late" && (lateLoading || lateError)) && list.length > 0 ? (
            <ul>
              {list.map((order) => (
                <li key={order.order_id} className="border-b border-line last:border-0">
                  <button type="button" onClick={() => openOrder(order.order_id)} className="flex w-full items-start justify-between gap-4 px-4 py-3 text-left transition-colors hover:bg-canvas">
                    <span>
                      <span className="block font-medium">{stateName(order.customer_state)} · {categoryLabel(order.category)}</span>
                      <span className="mt-1 flex flex-wrap items-center gap-2 text-sm text-muted">
                        {order.purchased_at} · promise {order.promised_days.toFixed(0)} days
                        <StatusBadge label={order.actual_late ? "Late" : "On time"} tone={order.actual_late ? "red" : "green"} />
                        {order.flagged ? <StatusBadge label="High risk" tone="amber" /> : null}
                      </span>
                    </span>
                    <span className="font-mono text-sm">{pct(order.late_probability)}</span>
                  </button>
                </li>
              ))}
            </ul>
          ) : null}
        </section>
      )}

      <Modal open={Boolean(selected)} title={selected ? `Order ${selected.order_id.slice(0, 8)}` : "Order"} onClose={() => setSelected(null)}>
        {selected ? (
          <div>
            <h3 className="font-serif text-2xl">{pct(selected.late_probability)} late-delivery score</h3>
            <p className="mt-2 text-sm text-muted">
              {stateName(selected.customer_state)} from {stateName(selected.seller_state)}
              {selected.distance_km ? ` · ${selected.distance_km.toFixed(0)} km` : ""}
              {" · "}
              {selected.actual_late ? "This order arrived late." : "This order arrived on time."}
            </p>
            <ul className="mt-4 space-y-3">
              {selected.reasons.map((reason) => (
                <li key={reason.text} className="border-t border-line pt-3 text-sm leading-6">{reason.text}</li>
              ))}
            </ul>
            <p className="mt-4 text-xs leading-5 text-muted">
              Reasons are the largest positive model contributions for this order. They describe the score, not a proven cause of delay.
            </p>
          </div>
        ) : null}
      </Modal>
    </div>
  );
}
