import { NextResponse } from "next/server";
import { loadReport } from "@/lib/data";

export const dynamic = "force-dynamic";

export async function GET() {
  const { report, source } = await loadReport();
  return NextResponse.json({
    source,
    kpi: report.kpi,
    incidents: report.incidents.map(({ series, series_after, ...rest }) => rest),
  });
}
