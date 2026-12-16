import { promises as fs } from "node:fs";
import path from "node:path";
import type { Loaded, Report } from "./types";

export function isReport(x: unknown): x is Report {
  const r = x as Report;
  return !!r && typeof r === "object" && !!r.kpi && Array.isArray(r.incidents) && r.incidents.length > 0;
}

export async function loadStatic(): Promise<Report> {
  const raw = await fs.readFile(path.join(process.cwd(), "public", "data", "simulation.json"), "utf-8");
  const parsed: unknown = JSON.parse(raw);
  if (!isReport(parsed)) throw new Error("simulation.json has an unexpected shape");
  return parsed;
}

/** Latest run from Neon when DATABASE_URL is set; any failure falls back to the bundled simulation. */
export async function loadReport(env: Record<string, string | undefined> = process.env): Promise<Loaded> {
  if (env.DATABASE_URL) {
    try {
      const { neon } = await import("@neondatabase/serverless");
      const sql = neon(env.DATABASE_URL);
      const rows = (await sql`SELECT report FROM runs ORDER BY id DESC LIMIT 1`) as { report: unknown }[];
      if (rows[0] && isReport(rows[0].report)) return { report: rows[0].report, source: "neon" };
    } catch (e) {
      console.error("neon load failed, using static data:", e instanceof Error ? e.name : "error"); // never log the DSN
    }
  }
  return { report: await loadStatic(), source: "static" };
}
