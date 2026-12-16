import { NextResponse } from "next/server";
import { loadReport } from "@/lib/data";
import { analyzeWithLlm, LlmError } from "@/lib/llm";

export const dynamic = "force-dynamic";

export async function POST(req: Request) {
  const body = (await req.json().catch(() => ({}))) as { id?: unknown };
  const { report } = await loadReport();
  const inc = report.incidents.find((i) => i.id === body.id);
  if (!inc) return NextResponse.json({ error: "unknown incident" }, { status: 404 });
  try {
    return NextResponse.json({ rca: await analyzeWithLlm(inc) });
  } catch (e) {
    if (e instanceof LlmError) {
      const status = e.code === "not_configured" ? 503 : 502;
      return NextResponse.json({ error: e.code, detail: e.message }, { status });
    }
    return NextResponse.json({ error: "internal" }, { status: 500 });
  }
}
