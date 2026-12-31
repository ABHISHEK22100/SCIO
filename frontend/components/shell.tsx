"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import {
  BookOpenCheck,
  Boxes,
  ChartNoAxesCombined,
  LayoutDashboard,
  Menu,
  Moon,
  PanelLeftClose,
  PanelLeftOpen,
  ShieldAlert,
  Sparkles,
  Sun,
  Truck,
  X,
} from "lucide-react";
import { motion, useReducedMotion } from "motion/react";
import { apiGet } from "@/lib/api";

const NAV = [
  { href: "/", label: "Overview", icon: LayoutDashboard, tone: "bg-accentsoft text-accenttext" },
  { href: "/demand", label: "Demand", icon: ChartNoAxesCombined, tone: "bg-bluesoft text-bluetext" },
  { href: "/deliveries", label: "Deliveries", icon: Truck, tone: "bg-redsoft text-redtext" },
  { href: "/watch", label: "Watchlist", icon: ShieldAlert, tone: "bg-ambersoft text-ambertext" },
  { href: "/restock", label: "Restock", icon: Boxes, tone: "bg-ambersoft text-ambertext" },
  { href: "/copilot", label: "Copilot", icon: Sparkles, tone: "bg-purplesoft text-purpletext" },
  { href: "/methods", label: "Methods", icon: BookOpenCheck, tone: "bg-accentsoft text-accenttext" },
];

export function Shell({ children }: { children: ReactNode }) {
  const pathname = usePathname();
  const reduce = useReducedMotion();
  const [open, setOpen] = useState(false);
  const [collapsed, setCollapsed] = useState(false);
  const [dark, setDark] = useState(false);
  const [alertCount, setAlertCount] = useState<number | null>(null);

  useEffect(() => {
    const stored = window.localStorage.getItem("scio-theme");
    const preferDark = stored ? stored === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
    setDark(preferDark);
    document.documentElement.classList.toggle("dark", preferDark);
    document.documentElement.classList.add("theme-ready");
    apiGet<{ alerts: unknown[] }>("/api/anomalies")
      .then((payload) => setAlertCount(payload.alerts.length))
      .catch(() => setAlertCount(null));
  }, []);

  function toggleTheme() {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    window.localStorage.setItem("scio-theme", next ? "dark" : "light");
  }

  return (
    <div className={`min-h-screen lg:grid ${collapsed ? "lg:grid-cols-[76px_1fr]" : "lg:grid-cols-[248px_1fr]"}`}>
      <aside className="hidden border-r border-line bg-surface lg:sticky lg:top-0 lg:flex lg:h-screen lg:flex-col">
        <Brand collapsed={collapsed} />
        <Nav pathname={pathname} collapsed={collapsed} alertCount={alertCount} indicatorId="nav-indicator-desktop" />
        <Footer dark={dark} collapsed={collapsed} onToggle={toggleTheme} onCollapse={() => setCollapsed((value) => !value)} />
      </aside>

      <div className="flex min-h-screen flex-col">
        <header className="flex items-center justify-between border-b border-line bg-surface px-4 py-3 lg:hidden">
          <Brand compact />
          <div className="flex items-center gap-2">
            <button type="button" onClick={toggleTheme} aria-label="Toggle color theme" className="rounded-full border border-line p-2 text-ink">
              {dark ? <Sun size={16} /> : <Moon size={16} />}
            </button>
            <button
              type="button"
              aria-label={open ? "Close menu" : "Open menu"}
              aria-expanded={open}
              className="rounded-full border border-line p-2"
              onClick={() => setOpen((value) => !value)}
            >
              {open ? <X size={18} /> : <Menu size={18} />}
            </button>
          </div>
        </header>
        {open ? (
          <div className="border-b border-line bg-surface px-3 py-3 lg:hidden">
            <Nav pathname={pathname} alertCount={alertCount} indicatorId="nav-indicator-mobile" onNavigate={() => setOpen(false)} />
            <p className="px-3 pt-3 text-xs text-muted">Built by Abhishek Kumar</p>
          </div>
        ) : null}
        <motion.main
          key={pathname}
          className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-6 lg:px-10 lg:py-8"
          initial={reduce ? false : { opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={reduce ? { duration: 0 } : { duration: 0.24 }}
        >
          {children}
        </motion.main>
      </div>
    </div>
  );
}

function Brand({ compact = false, collapsed = false }: { compact?: boolean; collapsed?: boolean }) {
  return (
    <div className={compact ? "" : "px-4 pb-4 pt-6"}>
      <div className="font-serif text-2xl tracking-tight">{collapsed ? "S" : "SCIO"}</div>
      {collapsed ? null : (
        <p className="mt-1 text-sm leading-5 text-muted">Marketplace Intelligence Platform</p>
      )}
    </div>
  );
}

function Nav({
  pathname,
  collapsed = false,
  alertCount,
  indicatorId,
  onNavigate,
}: {
  pathname: string;
  collapsed?: boolean;
  alertCount: number | null;
  indicatorId: string;
  onNavigate?: () => void;
}) {
  const reduce = useReducedMotion();
  return (
    <nav className="flex flex-1 flex-col gap-1 px-2" aria-label="Primary">
      {NAV.map((item) => {
        const active = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
        const Icon = item.icon;
        const badge = item.href === "/watch" && alertCount ? alertCount : null;
        return (
          <Link
            key={item.href}
            href={item.href}
            onClick={onNavigate}
            title={collapsed ? item.label : undefined}
            className={`group relative flex items-center gap-3 rounded-xl px-2 py-2 text-sm transition-colors ${
              active ? "text-ink" : "text-muted hover:bg-canvas hover:text-ink"
            } ${collapsed ? "justify-center" : ""}`}
          >
            {active ? (
              <motion.span
                layoutId={indicatorId}
                className="absolute inset-0 rounded-xl bg-accentsoft"
                transition={reduce ? { duration: 0 } : { type: "spring", stiffness: 420, damping: 34 }}
              />
            ) : null}
            <span className={`relative z-10 inline-flex h-8 w-8 items-center justify-center rounded-lg ${item.tone}`}>
              <Icon size={16} />
              {collapsed && badge ? (
                <span className="absolute -right-1 -top-1 rounded-full bg-amber px-1 text-[10px] font-medium text-[#14201c]">{badge}</span>
              ) : null}
            </span>
            {collapsed ? (
              <span className="pointer-events-none absolute left-full z-20 ml-2 hidden whitespace-nowrap rounded-md border border-line bg-surface px-2 py-1 text-xs text-ink shadow-sm group-hover:block group-focus-visible:block">
                {item.label}
                {badge ? ` · ${badge}` : ""}
              </span>
            ) : (
              <span className="relative z-10 flex flex-1 items-center justify-between gap-2">
                {item.label}
                {badge ? <span className="rounded-full bg-ambersoft px-1.5 py-0.5 text-[11px] font-medium text-ambertext">{badge}</span> : null}
              </span>
            )}
          </Link>
        );
      })}
    </nav>
  );
}

function Footer({
  dark,
  collapsed,
  onToggle,
  onCollapse,
}: {
  dark: boolean;
  collapsed: boolean;
  onToggle: () => void;
  onCollapse: () => void;
}) {
  return (
    <div className={`mt-auto flex items-center gap-2 px-3 py-4 text-xs text-muted ${collapsed ? "flex-col" : "justify-between px-4"}`}>
      {collapsed ? null : <span>Built by Abhishek Kumar</span>}
      <div className="flex items-center gap-2">
        <button type="button" onClick={onCollapse} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"} className="rounded-full border border-line p-2 text-ink">
          {collapsed ? <PanelLeftOpen size={14} /> : <PanelLeftClose size={14} />}
        </button>
        <button type="button" onClick={onToggle} aria-label="Toggle color theme" className="rounded-full border border-line p-2 text-ink">
          {dark ? <Sun size={14} /> : <Moon size={14} />}
        </button>
      </div>
    </div>
  );
}
