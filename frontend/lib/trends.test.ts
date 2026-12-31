import { describe, expect, it } from "vitest";
import { latestPair, relativeChange, trendFromChange, weightedLateRate } from "./trends";

describe("trends", () => {
  it("compares the latest complete month with the previous one", () => {
    const pair = latestPair([
      { month: "2018-06", orders: 6096, late_rate: 0.012, revenue: 1 },
      { month: "2018-07", orders: 6156, late_rate: 0.034, revenue: 2 },
      { month: "2018-08", orders: 6351, late_rate: 0.062, revenue: 3 },
    ]);
    expect(pair?.latest.month).toBe("2018-08");
    expect(pair?.previous.month).toBe("2018-07");
  });

  it("marks a rising late rate as a bad trend", () => {
    const change = relativeChange(0.062, 0.034);
    const trend = trendFromChange(change, { higherIsBetter: false, periodLabel: "Jul" });
    expect(trend?.direction).toBe("up");
    expect(trend?.tone).toBe("bad");
  });

  it("weights a window late rate by orders", () => {
    const rate = weightedLateRate(
      [
        { month: "2018-07", orders: 100, late_rate: 0.1, revenue: 1 },
        { month: "2018-08", orders: 300, late_rate: 0.2, revenue: 1 },
      ],
      ["2018-07", "2018-08"],
    );
    expect(rate).toBeCloseTo(0.175);
  });
});
