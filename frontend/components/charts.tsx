"use client";

import { useEffect, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

type Point = Record<string, string | number | null>;
type Tone = "ink" | "accent" | "blue" | "red" | "green" | "amber" | "purple";

function usePalette() {
  const [palette, setPalette] = useState({
    ink: "#14201c",
    accent: "#0f766e",
    blue: "#2563eb",
    red: "#dc2626",
    green: "#16a34a",
    amber: "#d97706",
    purple: "#7c3aed",
    muted: "#4d5c57",
    line: "#d9e1de",
    surface: "#ffffff",
  });
  const [reduce, setReduce] = useState(false);

  useEffect(() => {
    const read = () => {
      const style = getComputedStyle(document.documentElement);
      setPalette({
        ink: style.getPropertyValue("--ink").trim() || "#14201c",
        accent: style.getPropertyValue("--accent").trim() || "#0f766e",
        blue: style.getPropertyValue("--blue").trim() || "#2563eb",
        red: style.getPropertyValue("--red").trim() || "#dc2626",
        green: style.getPropertyValue("--green").trim() || "#16a34a",
        amber: style.getPropertyValue("--amber").trim() || "#d97706",
        purple: style.getPropertyValue("--purple").trim() || "#7c3aed",
        muted: style.getPropertyValue("--muted").trim() || "#4d5c57",
        line: style.getPropertyValue("--line").trim() || "#d9e1de",
        surface: style.getPropertyValue("--surface").trim() || "#ffffff",
      });
      setReduce(window.matchMedia("(prefers-reduced-motion: reduce)").matches);
    };
    read();
    const observer = new MutationObserver(read);
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["class"] });
    return () => observer.disconnect();
  }, []);

  return { palette, reduce };
}

function strokeFor(tone: Tone, palette: ReturnType<typeof usePalette>["palette"]) {
  return palette[tone];
}

export function TrendChart({
  data,
  x,
  series,
  height = 280,
  valueSuffix = "",
}: {
  data: Point[];
  x: string;
  series: { key: string; label: string; tone: Tone; dashed?: boolean }[];
  height?: number;
  valueSuffix?: string;
}) {
  const { palette, reduce } = usePalette();
  return (
    <div>
      <div style={{ width: "100%", height }}>
        <ResponsiveContainer>
          <LineChart data={data} margin={{ top: 8, right: 12, left: 0, bottom: 0 }}>
            <CartesianGrid stroke={palette.line} vertical={false} />
            <XAxis dataKey={x} tick={{ fill: palette.muted, fontSize: 12 }} tickLine={false} axisLine={false} minTickGap={28} />
            <YAxis tick={{ fill: palette.muted, fontSize: 12 }} tickLine={false} axisLine={false} width={46} />
            <Tooltip
              cursor={{ stroke: palette.line }}
              content={({ active, payload, label }) => {
                if (!active || !payload?.length) return null;
                return (
                  <div className="rounded-xl border border-line bg-surface px-3 py-2 text-sm shadow-sm">
                    <p className="font-medium text-ink">{label}</p>
                    <ul className="mt-1 space-y-1">
                      {payload.map((item) => (
                        <li key={String(item.dataKey)} className="flex items-center justify-between gap-4 text-muted">
                          <span className="inline-flex items-center gap-2">
                            <span className="h-2 w-2 rounded-full" style={{ background: String(item.color) }} />
                            {item.name}
                          </span>
                          <span className="font-mono text-ink">
                            {item.value == null ? "—" : `${item.value}${valueSuffix}`}
                          </span>
                        </li>
                      ))}
                    </ul>
                  </div>
                );
              }}
            />
            {series.map((item) => (
              <Line
                key={item.key}
                type="monotone"
                dataKey={item.key}
                name={item.label}
                stroke={strokeFor(item.tone, palette)}
                strokeWidth={2}
                dot={false}
                strokeDasharray={item.dashed ? "5 4" : undefined}
                connectNulls={false}
                isAnimationActive={!reduce}
                animationDuration={500}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="mt-3 flex flex-wrap gap-4 text-xs text-muted">
        {series.map((item) => (
          <span key={item.key} className="inline-flex items-center gap-2">
            <span
              className="inline-block h-0.5 w-5"
              style={{
                background: strokeFor(item.tone, palette),
                backgroundImage: item.dashed ? `repeating-linear-gradient(90deg, ${strokeFor(item.tone, palette)} 0 6px, transparent 6px 10px)` : undefined,
              }}
            />
            {item.label}
          </span>
        ))}
      </div>
    </div>
  );
}
