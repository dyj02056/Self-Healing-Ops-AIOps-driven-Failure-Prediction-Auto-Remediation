import { describe, expect, it } from "vitest";
import { isReport, loadReport } from "../lib/data";

describe("data loader", () => {
  it("falls back to static simulation without DATABASE_URL", async () => {
    const { report, source } = await loadReport({});
    expect(source).toBe("static");
    expect(report.incidents).toHaveLength(9);
    expect(report.kpi.auto_resolved).toBe(9);
  });
  it("falls back when the database is unreachable", async () => {
    const { source } = await loadReport({ DATABASE_URL: "postgres://u:p@127.0.0.1:1/db" });
    expect(source).toBe("static");
  });
  it("validates report shape", () => {
    expect(isReport({})).toBe(false);
    expect(isReport(null)).toBe(false);
    expect(isReport({ kpi: {}, incidents: [] })).toBe(false);
  });
});
