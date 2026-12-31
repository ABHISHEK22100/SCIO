"use client";

import { useMemo, useState } from "react";
import { motion, useReducedMotion } from "motion/react";
import { ShieldAlert } from "lucide-react";
import { Tabs } from "@/components/tabs";
import { EmptyState, ErrorState, LoadingState, PageHeader, StatusBadge } from "@/components/ui";
import { useApi } from "@/components/use-api";
import { shortDate } from "@/lib/format";

function readable(detail: string): string {
  return detail.replace(/\d{4}-\d{2}-\d{2}/g, (value) => shortDate(value));
}

type Alert = {
  id: string;
  kind: string;
  severity: string;
  week: string;
  entity: string;
  title: string;
  detail: string;
  score: number;
};

type Payload = {
  alerts: Alert[];
  counts: { demand: number; delivery: number; pattern: number };
  evaluation_note: string;
};

const KINDS = [
  { id: "", label: "All kinds" },
  { id: "delivery", label: "Delivery" },
  { id: "demand", label: "Demand" },
  { id: "pattern", label: "Pattern" },
];

const TABS = [
  { id: "all", label: "All Alerts" },
  { id: "critical", label: "Critical" },
  { id: "warnings", label: "Warnings" },
];

export default function WatchPage() {
  const [kind, setKind] = useState("");
  const [tab, setTab] = useState("all");
  const reduce = useReducedMotion();
  const { data, error, loading, reload } = useApi<Payload>("/api/anomalies");
  const alerts = useMemo(() => {
    if (!data) return [];
    return data.alerts.filter((row) => {
      if (kind && row.kind !== kind) return false;
      if (tab === "critical") return row.severity === "high";
      if (tab === "warnings") return row.severity === "medium";
      return true;
    });
  }, [data, kind, tab]);

  if (loading) return <LoadingState label="Loading the watchlist" />;
  if (error || !data) return <ErrorState message={error ?? "No watchlist payload"} onRetry={reload} />;

  const critical = data.alerts.filter((row) => row.severity === "high").length;
  const warnings = data.alerts.filter((row) => row.severity === "medium").length;

  return (
    <div>
      <PageHeader
        kicker="Review candidates, not confirmed incidents"
        title="Where the week looked unusual"
        insight={`${data.counts.delivery} late-rate weeks, ${data.counts.demand} category demand breaks, and ${data.counts.pattern} unusual operating weeks. ${data.evaluation_note}`}
      />

      <Tabs tabs={TABS} value={tab} onChange={setTab} />
      <p className="mb-4 text-sm text-muted">
        {critical} critical and {warnings} warning alerts. This extract does not record a resolved state, so closed alerts are not shown as a separate list.
      </p>

      <div className="mb-4 flex flex-wrap gap-2">
        {KINDS.map((item) => (
          <button
            key={item.id || "all"}
            type="button"
            onClick={() => setKind(item.id)}
            className={`btn ${kind === item.id ? "btn-primary" : "btn-secondary"}`}
          >
            {item.label}
          </button>
        ))}
      </div>

      {alerts.length === 0 ? (
        <EmptyState icon={ShieldAlert} title="Nothing in this filter" detail="Choose another severity or watchlist type to see the remaining alerts." />
      ) : (
        <ul className="space-y-3">
          {alerts.map((alert, index) => (
            <motion.li
              key={alert.id}
              className="card px-5 py-4"
              initial={reduce ? false : { opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={reduce ? { duration: 0 } : { duration: 0.2, delay: Math.min(index, 8) * 0.03 }}
            >
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="flex flex-wrap items-center gap-2">
                    <p className="font-medium">{alert.title}</p>
                    <StatusBadge label={alert.severity === "high" ? "Critical" : "Warning"} tone={alert.severity === "high" ? "red" : "amber"} />
                  </div>
                  <p className="mt-1 text-sm leading-6 text-muted">{readable(alert.detail)}</p>
                </div>
                <p className="shrink-0 text-sm text-muted">{shortDate(alert.week)}</p>
              </div>
            </motion.li>
          ))}
        </ul>
      )}
    </div>
  );
}
