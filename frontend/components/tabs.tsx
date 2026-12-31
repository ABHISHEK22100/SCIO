"use client";

import { motion, useReducedMotion } from "motion/react";

export function Tabs({
  tabs,
  value,
  onChange,
}: {
  tabs: { id: string; label: string }[];
  value: string;
  onChange: (id: string) => void;
}) {
  const reduce = useReducedMotion();
  return (
    <div role="tablist" className="mb-5 flex flex-wrap gap-1 rounded-full border border-line bg-surface p-1">
      {tabs.map((tab) => {
        const active = tab.id === value;
        return (
          <button
            key={tab.id}
            type="button"
            role="tab"
            aria-selected={active}
            onClick={() => onChange(tab.id)}
            className={`relative rounded-full px-3 py-1.5 text-sm ${active ? "text-ink" : "text-muted hover:text-ink"}`}
          >
            {active ? (
              <motion.span
                layoutId="tab-indicator"
                className="absolute inset-0 rounded-full bg-accentsoft"
                transition={reduce ? { duration: 0 } : { type: "spring", stiffness: 420, damping: 34 }}
              />
            ) : null}
            <span className="relative z-10">{tab.label}</span>
          </button>
        );
      })}
    </div>
  );
}
