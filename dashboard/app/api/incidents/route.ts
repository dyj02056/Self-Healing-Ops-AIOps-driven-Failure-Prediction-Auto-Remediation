import { NextResponse } from "next/server";
import { loadReport } from "@/lib/data";

export const dynamic = "force-dynamic";

export async function GET(req: Request) {
  // Optional protection: when INCIDENTS_API_TOKEN is set, require "Authorization: Bearer <token>".
  const token = process.env.INCIDENTS_API_TOKEN;
  if (token && req.headers.get("authorization") !== `Bearer ${token}`) {
    return NextResponse.json({ error: "unauthorized" }, { status: 401 });
  }
  const { report, source } = await loadReport();
  return NextResponse.json({
    source,
    kpi: report.kpi,
    incidents: report.incidents.map(({ series, series_after, alertmanager_payload, ...rest }) => rest),
  });
}
