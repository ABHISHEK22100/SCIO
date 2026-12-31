export function pct(value: number, digits = 1): string {
  return `${(value * 100).toFixed(digits)}%`;
}

export function num(value: number, digits = 0): string {
  return value.toLocaleString("en-US", {
    maximumFractionDigits: digits,
    minimumFractionDigits: digits,
  });
}

export function brl(value: number): string {
  return value.toLocaleString("en-US", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: 0,
  });
}

export function shortDate(value: string): string {
  const date = new Date(`${value}T00:00:00`);
  return date.toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}

export const STATE_NAMES: Record<string, string> = {
  AC: "Acre",
  AL: "Alagoas",
  AP: "Amapa",
  AM: "Amazonas",
  BA: "Bahia",
  CE: "Ceara",
  DF: "Distrito Federal",
  ES: "Espirito Santo",
  GO: "Goias",
  MA: "Maranhao",
  MT: "Mato Grosso",
  MS: "Mato Grosso do Sul",
  MG: "Minas Gerais",
  PA: "Para",
  PB: "Paraiba",
  PR: "Parana",
  PE: "Pernambuco",
  PI: "Piaui",
  RJ: "Rio de Janeiro",
  RN: "Rio Grande do Norte",
  RS: "Rio Grande do Sul",
  RO: "Rondonia",
  RR: "Roraima",
  SC: "Santa Catarina",
  SP: "Sao Paulo",
  SE: "Sergipe",
  TO: "Tocantins",
};

export function stateName(code: string | null | undefined): string {
  if (!code) return "Unknown";
  return STATE_NAMES[code] ?? code;
}

export function categoryLabel(name: string): string {
  if (name === "Health Beauty") return "Health & beauty";
  if (name === "Bed Bath Table") return "Bed, bath & table";
  if (name === "Computers Accessories") return "Computers & accessories";
  if (name === "Watches Gifts") return "Watches & gifts";
  if (name === "Sports Leisure") return "Sports & leisure";
  if (name === "Furniture Decor") return "Furniture & decor";
  if (name === "Garden Tools") return "Garden tools";
  if (name === "Cool Stuff") return "Cool stuff";
  return name;
}

export function modelLabel(name: string): string {
  const labels: Record<string, string> = {
    holt: "Holt trend",
    moving_average_4: "4-week average",
    moving_average_8: "8-week average",
    seasonal_naive: "Seasonal naive",
    xgboost: "XGBoost",
    xgboost_monotone: "XGBoost, promise-constrained",
    logistic: "Logistic regression",
    promised_window: "Promise-window rule",
    majority: "Always on time",
  };
  return labels[name] ?? name;
}
