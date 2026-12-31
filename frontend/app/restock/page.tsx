"use client";

import { useState } from "react";
import { Boxes, PackageCheck, Warehouse } from "lucide-react";
import { Tabs } from "@/components/tabs";
import { ErrorState, Kpi, LoadingState, PageHeader, ScopeBadge, StatusBadge } from "@/components/ui";
import { useApi } from "@/components/use-api";
import { apiPost } from "@/lib/api";
import { categoryLabel, num, pct } from "@/lib/format";

type Restock = {
  lead_weeks: number;
  service_level: number;
  demand_shock: number;
  assumption: string;
  summary: {
    fill_rate: number;
    naive_fill_rate: number;
    unmet_units: number;
    avg_on_hand: number;
    naive_avg_on_hand: number;
  };
  categories: {
    category: string;
    recent_weekly_demand: number;
    reorder_point: number;
    safety_stock: number;
    fill_rate: number;
    naive_fill_rate: number;
    unmet_units: number;
    avg_on_hand: number;
  }[];
};

const TABS = [
  { id: "overview", label: "Inventory Overview" },
  { id: "recommendations", label: "Recommendations" },
  { id: "scenario", label: "Scenario Simulator" },
];

export default function RestockPage() {
  const initial = useApi<Restock>("/api/restock");
  const [tab, setTab] = useState("overview");
  const [scenario, setScenario] = useState<Restock | null>(null);
  const [lead, setLead] = useState(2);
  const [service, setService] = useState(0.95);
  const [shock, setShock] = useState(0);
  const [busy, setBusy] = useState(false);
  const [scenarioError, setScenarioError] = useState<string | null>(null);

  const data = scenario ?? initial.data;

  async function runScenario() {
    setBusy(true);
    setScenarioError(null);
    try {
      const result = await apiPost<Restock>("/api/restock/scenario", {
        lead_weeks: lead,
        service_level: service,
        demand_shock: shock,
      });
      setScenario(result);
    } catch (err) {
      setScenarioError(err instanceof Error ? err.message : "Scenario failed");
    } finally {
      setBusy(false);
    }
  }

  if (initial.loading && !data) return <LoadingState label="Replaying the restock policy" />;
  if (initial.error || !data) return <ErrorState message={initial.error ?? "No restock payload"} onRetry={initial.reload} />;

  return (
    <div>
      <PageHeader
        kicker="Planning simulation on observed demand"
        title="What to cover before the next replenishment"
        insight={`On the eight-week holdout the reorder policy filled ${pct(data.summary.fill_rate)} of units while holding ${num(data.summary.avg_on_hand)} units on hand on average. Ordering last week’s demand filled ${pct(data.summary.naive_fill_rate)} and held ${num(data.summary.naive_avg_on_hand)}.`}
      />

      <Tabs tabs={TABS} value={tab} onChange={setTab} />
      {scenario ? <p className="mb-4 text-sm text-muted">Showing a replayed scenario: lead {data.lead_weeks} weeks, service {pct(data.service_level, 0)}, demand shock {data.demand_shock > 0 ? "+" : ""}{pct(data.demand_shock, 0)}.</p> : null}

      {tab === "overview" ? (
        <section className="grid gap-3 sm:grid-cols-3">
          <Kpi label="Policy fill rate" value={pct(data.summary.fill_rate)} hint={`${num(data.summary.unmet_units)} units unmet`} icon={PackageCheck} tone="green" scope="Simulated" />
          <Kpi label="Policy stock on hand" value={num(data.summary.avg_on_hand)} hint="Average units across categories" icon={Warehouse} tone="amber" scope="Simulated" index={1} />
          <Kpi label="Naive stock on hand" value={num(data.summary.naive_avg_on_hand)} hint={`Naive fill rate ${pct(data.summary.naive_fill_rate)}`} icon={Boxes} tone="amber" scope="Simulated" index={2} />
        </section>
      ) : null}

      {tab === "recommendations" ? (
        <section className="card overflow-x-auto">
          <div className="flex flex-wrap items-center gap-2 px-4 pt-4">
            <h2 className="font-serif text-2xl">Category recommendations</h2>
            <ScopeBadge scope="Simulated" />
          </div>
          <p className="px-4 pt-1 text-sm text-muted">{data.assumption}</p>
          <table className="mt-3 w-full text-left text-sm">
            <thead className="text-muted">
              <tr className="border-b border-line">
                <th className="px-4 py-3 font-medium">Category</th>
                <th className="px-4 py-3 font-medium">Recent weekly demand</th>
                <th className="px-4 py-3 font-medium">Reorder point</th>
                <th className="px-4 py-3 font-medium">Safety stock</th>
                <th className="px-4 py-3 font-medium">Holdout fill</th>
              </tr>
            </thead>
            <tbody>
              {data.categories.map((row) => (
                <tr key={row.category} className="border-b border-line last:border-0">
                  <td className="px-4 py-3">{categoryLabel(row.category)}</td>
                  <td className="px-4 py-3">{num(row.recent_weekly_demand)}</td>
                  <td className="px-4 py-3">{num(row.reorder_point)}</td>
                  <td className="px-4 py-3">{num(row.safety_stock)}</td>
                  <td className="px-4 py-3">
                    <StatusBadge label={pct(row.fill_rate)} tone={row.fill_rate < 0.95 ? "amber" : "green"} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ) : null}

      {tab === "scenario" ? (
        <section className="card p-5">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="font-serif text-2xl">What-if</h2>
            <ScopeBadge scope="Simulated" />
          </div>
          <p className="mt-1 text-sm text-muted">{data.assumption}</p>
          <div className="mt-4 grid gap-4 md:grid-cols-3">
            <label className="text-sm">
              Lead time, weeks
              <input type="range" min={1} max={6} value={lead} onChange={(event) => setLead(Number(event.target.value))} className="mt-2 w-full" />
              <span className="text-muted">{lead}</span>
            </label>
            <label className="text-sm">
              Service level
              <input type="range" min={0.8} max={0.99} step={0.01} value={service} onChange={(event) => setService(Number(event.target.value))} className="mt-2 w-full" />
              <span className="text-muted">{pct(service, 0)}</span>
            </label>
            <label className="text-sm">
              Demand shock
              <input type="range" min={-0.2} max={0.4} step={0.05} value={shock} onChange={(event) => setShock(Number(event.target.value))} className="mt-2 w-full" />
              <span className="text-muted">{shock > 0 ? "+" : ""}{pct(shock, 0)}</span>
            </label>
          </div>
          <div className="mt-4 flex flex-wrap gap-2">
            <button type="button" onClick={runScenario} disabled={busy} className="btn btn-primary">
              {busy ? "Replaying…" : "Replay holdout"}
            </button>
            {scenario ? (
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  setScenario(null);
                  setLead(2);
                  setService(0.95);
                  setShock(0);
                }}
              >
                Reset to default
              </button>
            ) : null}
          </div>
          {scenarioError ? <p className="mt-2 text-sm text-red">{scenarioError}</p> : null}
          {scenario ? (
            <div className="mt-5 grid gap-3 sm:grid-cols-3">
              <Kpi label="Scenario fill rate" value={pct(scenario.summary.fill_rate)} hint={`${num(scenario.summary.unmet_units)} units unmet`} scope="Simulated" />
              <Kpi label="Scenario stock" value={num(scenario.summary.avg_on_hand)} hint="Average units on hand" scope="Simulated" index={1} />
              <Kpi label="Naive stock" value={num(scenario.summary.naive_avg_on_hand)} hint={`Naive fill ${pct(scenario.summary.naive_fill_rate)}`} scope="Simulated" index={2} />
            </div>
          ) : null}
        </section>
      ) : null}
    </div>
  );
}
