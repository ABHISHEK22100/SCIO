import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["var(--font-sans)", "ui-sans-serif", "system-ui"],
        serif: ["var(--font-serif)", "ui-serif", "Georgia"],
        mono: ["var(--font-mono)", "ui-monospace", "monospace"],
      },
      colors: {
        canvas: "var(--canvas)",
        surface: "var(--surface)",
        ink: "var(--ink)",
        muted: "var(--muted)",
        line: "var(--line)",
        accent: "var(--accent)",
        accentsoft: "var(--accent-soft)",
        accenttext: "var(--accent-text)",
        blue: "var(--blue)",
        bluesoft: "var(--blue-soft)",
        bluetext: "var(--blue-text)",
        purple: "var(--purple)",
        purplesoft: "var(--purple-soft)",
        purpletext: "var(--purple-text)",
        green: "var(--green)",
        greensoft: "var(--green-soft)",
        greentext: "var(--green-text)",
        amber: "var(--amber)",
        ambersoft: "var(--amber-soft)",
        ambertext: "var(--amber-text)",
        red: "var(--red)",
        redsoft: "var(--red-soft)",
        redtext: "var(--red-text)",
      },
      boxShadow: {
        card: "0 1px 0 rgba(28, 25, 23, 0.04)",
      },
    },
  },
  plugins: [],
};

export default config;
