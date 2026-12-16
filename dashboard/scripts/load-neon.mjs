// Usage: DATABASE_URL=... node scripts/load-neon.mjs [path/to/simulation.json]
// Creates the schema (db/schema.sql) and stores one run + incidents + actions over Neon's HTTPS driver.
import { readFileSync } from "node:fs";
import { neon } from "@neondatabase/serverless";

const url = process.env.DATABASE_URL;
if (!url) { console.error("DATABASE_URL is not set"); process.exit(1); }
const sql = neon(url);
const report = JSON.parse(readFileSync(process.argv[2] ?? "public/data/simulation.json", "utf-8"));
const schema = readFileSync(new URL("../../db/schema.sql", import.meta.url), "utf-8");

for (const stmt of schema.split(";").map((s) => s.replace(/--.*$/gm, "").trim()).filter(Boolean)) await sql.query(stmt);
const [run] = await sql.query("INSERT INTO runs(seed, mode, kpi, report) VALUES ($1,$2,$3,$4) RETURNING id",
  [report.seed, report.kpi.mode, JSON.stringify(report.kpi), JSON.stringify(report)]);
for (const i of report.incidents) {
  const { series, series_after, ...payload } = i;
  const [row] = await sql.query(
    `INSERT INTO incidents(run_id,scenario,domain,title,instance,severity,detect_t,lead_time_min,resolved,mttr_auto_min,payload)
     VALUES ($1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11) RETURNING id`,
    [run.id, i.id, i.domain, i.title, i.instance, i.alert?.severity ?? null, i.detect_t ?? null, i.lead_time_min ?? null,
     i.resolved, i.mttr_auto_min ?? null, JSON.stringify(payload)]);
  if (i.action) await sql.query("INSERT INTO actions(incident_id,playbook,command,status,reason) VALUES ($1,$2,$3,$4,$5)",
    [row.id, i.action.playbook, i.action.command, i.action.status, i.action.reason]);
}
const [c] = await sql.query("SELECT (SELECT count(*) FROM incidents WHERE run_id=$1) AS incidents, (SELECT count(*) FROM actions) AS actions", [run.id]);
console.log(`run_id=${run.id} incidents=${c.incidents} actions=${c.actions}`);
