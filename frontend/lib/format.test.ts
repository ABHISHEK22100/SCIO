import { describe, expect, it } from "vitest";
import { modelLabel, pct, stateName } from "./format";

describe("format", () => {
  it("renders rates as percentages", () => {
    expect(pct(0.9323)).toBe("93.2%");
  });

  it("expands Brazilian state codes", () => {
    expect(stateName("SP")).toBe("Sao Paulo");
  });

  it("labels the selected demand model", () => {
    expect(modelLabel("holt")).toBe("Holt trend");
  });
});
