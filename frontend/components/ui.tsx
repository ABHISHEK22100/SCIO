"use client";

import type { LucideIcon } from "lucide-react";
import { AlertCircle, Inbox, TrendingDown, TrendingUp } from "lucide-react";
import { motion, useReducedMotion } from "motion/react";
import type { Trend } from "@/lib/trends";

export type Tone = "teal" | "blue" | "purple" | "green" | "amber" | "red";

const TONE_ICON: Record<Tone, string> = {
  teal: "bg-accentsoft text-accenttext",
  blue: "bg-bluesoft text-bluetext",
  purple: "bg-purplesoft text-purpletext",
  green: "bg-greensoft text-greentext",
  amber: "bg-ambersoft text-ambertext",
  red: "bg-redsoft text-redtext",
};

export function PageHeader({
  kicker,
  title,
  insight,
  freshness = "Data through 26 Aug 2018",
}: {
  kicker: string;
  title: string;
  insight?: string;
  freshness?: string;
}) {
  return (
    <header className="mb-6">
      <div className="flex flex-wrap items-center gap-2">
        <p className="text-xs uppercase tracking-[0.16em] text-muted">{kicker}</p>
        <span className="rounded-full border border-line bg-surface px-2 py-0.5 text-[11px] text-muted">{freshness}</span>
      </div>
      <h1 className="mt-2 font-serif text-3xl tracking-tight sm:text-4xl">{title}</h1>
      {insight ? <p className="mt-3 max-w-3xl text-base leading-7 text-muted">{insight}</p> : null}
    </header>
  );
}

export function ScopeBadge({ scope }: { scope: "Historical" | "Holdout" | "Simulated" | "Forecast" }) {
  const tone =
    scope === "Holdout" ? "bg-bluesoft text-bluetext" : scope === "Simulated" || scope === "Forecast" ? "bg-ambersoft text-ambertext" : "bg-accentsoft text-accenttext";
  return <span className={`shrink-0 rounded-full px-2 py-0.5 text-[11px] font-medium ${tone}`}>{scope}</span>;
}

export function StatusBadge({ label, tone }: { label: string; tone: Tone }) {
  return <span className={`rounded-full px-2 py-0.5 text-[11px] font-medium ${TONE_ICON[tone]}`}>{label}</span>;
}

export function Kpi({
  label,
  value,
  hint,
  icon: Icon,
  tone = "teal",
  trend,
  scope,
  index = 0,
}: {
  label: string;
  value: string;
  hint?: string;
  icon?: LucideIcon;
  tone?: Tone;
  trend?: Trend | null;
  scope?: "Historical" | "Holdout" | "Simulated" | "Forecast";
  index?: number;
}) {
  const reduce = useReducedMotion();
  const TrendIcon = trend?.direction === "down" ? TrendingDown : TrendingUp;
  const trendClass = trend?.tone === "good" ? "text-greentext" : trend?.tone === "bad" ? "text-redtext" : "text-muted";

  return (
    <motion.div
      className="card px-4 py-4"
      initial={reduce ? false : { opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={reduce ? { duration: 0 } : { duration: 0.28, delay: index * 0.04 }}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex min-w-0 items-center gap-2">
          {Icon ? (
            <span className={`inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-lg ${TONE_ICON[tone]}`}>
              <Icon size={14} />
            </span>
          ) : null}
          <p className="text-xs uppercase tracking-[0.08em] text-muted">{label}</p>
        </div>
        {scope ? <ScopeBadge scope={scope} /> : null}
      </div>
      <p className="mt-3 font-serif text-3xl tracking-tight">{value}</p>
      {trend ? (
        <p className={`mt-1 inline-flex items-center gap-1 text-sm ${trendClass}`}>
          {trend.direction === "flat" ? null : <TrendIcon size={14} />}
          {trend.label}
        </p>
      ) : null}
      {hint ? <p className="mt-1 text-sm text-muted">{hint}</p> : null}
    </motion.div>
  );
}

export function LoadingState({ label = "Loading the latest snapshot" }: { label?: string }) {
  return (
    <div className="space-y-3" role="status" aria-label={label}>
      <div className="skeleton h-8 w-48" />
      <div className="grid gap-3 sm:grid-cols-3">
        <div className="skeleton h-28" />
        <div className="skeleton h-28" />
        <div className="skeleton h-28" />
      </div>
      <div className="skeleton h-64" />
      <p className="text-sm text-muted">{label}…</p>
    </div>
  );
}

export function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="card px-5 py-8">
      <div className="flex items-center gap-2">
        <span className="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-redsoft text-red">
          <AlertCircle size={16} />
        </span>
        <p className="font-medium">The desk could not load this view.</p>
      </div>
      <p className="mt-2 text-sm text-muted">{message}</p>
      {onRetry ? (
        <button type="button" onClick={onRetry} className="btn btn-primary mt-4">
          Try again
        </button>
      ) : null}
    </div>
  );
}

export function EmptyState({ title, detail, icon: Icon = Inbox }: { title: string; detail: string; icon?: LucideIcon }) {
  return (
    <div className="card px-5 py-8">
      <span className="inline-flex h-9 w-9 items-center justify-center rounded-lg bg-accentsoft text-accent">
        <Icon size={16} />
      </span>
      <p className="mt-3 font-medium">{title}</p>
      <p className="mt-2 text-sm text-muted">{detail}</p>
    </div>
  );
}
