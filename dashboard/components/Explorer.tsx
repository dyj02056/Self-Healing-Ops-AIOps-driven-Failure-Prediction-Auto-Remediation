"use client";
import { useState } from "react";
import { Bell, Eye, RefreshCw, Terminal, Wrench, HeartPulse, Lightbulb, Sparkles, Cpu } from "lucide-react";
import type { Incident, Rca } from "@/lib/types";
import { DOMAIN_META } from "@/lib/meta";
import { DomainIcon } from "./Icons";
import { Chart } from "./Chart";

export function Explorer({ incidents }: { incidents: Incident[] }) {
  const [sel, setSel] = useState(0);
  const [llm, setLlm] = useState<Record<string, Rca>>({});
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const base = incidents[sel];
  const inc = { ...base, rca: llm[base.id] ?? base.rca };
  async function generate() {
    setBusy(true); setErr(null);
    try {
      const r = await fetch("/api/rca", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ id: base.id }) });
      const j = await r.json();
      if (!r.ok) throw new Error(j.error === "not_configured" ? "LLM_API_KEY가 설정되지 않았습니다" : `LLM 호출 실패 (${j.detail ?? j.error})`);
      setLlm((m) => ({ ...m, [base.id]: j.rca }));
    } catch (e) { setErr(e instanceof Error ? e.message : "오류"); } finally { setBusy(false); }
  }
  const c = DOMAIN_META[inc.domain].color;
  const steps = [
    { i: <Eye size={14} color="#fbbf24" />, t: "증상", d: `${inc.fault_t}분` },
    { i: <Bell size={14} color="#38bdf8" />, t: "탐지·알림", d: inc.alert ? `${inc.alert.alertname} @${inc.detect_t}분` : "-" },
    { i: <Cpu size={14} color="#a78bfa" />, t: "룰 매칭", d: inc.rule ?? "-" },
    { i: <Wrench size={14} color="#a78bfa" />, t: "조치", d: inc.action ? inc.action.playbook.replace("playbooks/", "") : "-" },
    { i: <HeartPulse size={14} color="#34d399" />, t: "복구", d: inc.recovered_t ? `${inc.recovered_t}분 (MTTR ${inc.mttr_auto_min}분)` : "-" },
  ];
  return (
    <div className="explorer">
      <div className="list" role="tablist" aria-label="사건 목록">
        {incidents.map((i, n) => (
          <button key={i.id} role="tab" aria-selected={n === sel} onClick={() => setSel(n)} style={{ ["--c" as string]: DOMAIN_META[i.domain].color }} data-testid={`inc-${i.id}`}>
            <span style={{ color: DOMAIN_META[i.domain].color }}><DomainIcon d={i.domain} /></span>
            <span style={{ flex: 1 }}>{i.title}<small>{i.instance}</small></span>
            <span className={`tag ${i.resolved ? "ok" : "bad"}`}>{i.resolved ? "복구" : "미해결"}</span>
          </button>
        ))}
      </div>
      <div className="card detail" role="tabpanel" data-testid="detail">
        <h3 style={{ color: c }}>{inc.title} <span className="tag warn">{inc.predictive ? `장애 ${inc.lead_time_min}분 전 예측` : "발생 직후 대응"}</span></h3>
        <div style={{ color: "#93a0bf", fontSize: ".8rem" }}>{inc.alert?.summary}</div>
        <div className="legend">
          <span><i style={{ background: c }} />조치 전</span><span><i style={{ background: "#fb7185" }} />조치 안 했을 때</span><span><i style={{ background: "#34d399" }} />조치 후</span>
        </div>
        <Chart inc={inc} />
        <ol className="steps">{steps.map((s) => <li key={s.t}><b>{s.i}{s.t}</b><span>{s.d}</span></li>)}</ol>
        <div className="two">
          <div>
            <b style={{ fontSize: ".85rem", display: "flex", gap: 6, alignItems: "center" }}><Terminal size={14} />실행 명령 (dry-run)</b>
            <pre>{inc.action?.command}</pre>
            <pre>{inc.action?.primitive}</pre>
          </div>
          <div className="rca">
            <b style={{ fontSize: ".85rem", display: "flex", gap: 6, alignItems: "center" }}><Sparkles size={14} color="#fbbf24" />원인 분석 초안 <span className="tag warn">{inc.rca?.source === "llm" ? `LLM ${inc.rca.model}` : "규칙 기반"}</span></b>
            <button onClick={generate} disabled={busy} data-testid="rca-btn" style={{ marginTop: 8, background: "#18223d", color: "#e6ebf7", border: "1px solid #24304f", borderRadius: 8, padding: "4px 10px", fontSize: ".75rem", cursor: "pointer", display: "inline-flex", gap: 6, alignItems: "center" }}><RefreshCw size={12} aria-hidden />{busy ? "생성 중…" : "LLM으로 다시 분석"}</button>
            {err && <div role="alert" style={{ color: "#fb7185", fontSize: ".76rem", marginTop: 6 }}>{err}</div>}
            <div style={{ fontSize: ".85rem", marginTop: 6 }}>{inc.rca?.summary}</div>
            <ul>{inc.rca?.next_steps.map((s) => <li key={s}><Lightbulb size={11} aria-hidden /> {s}</li>)}</ul>
          </div>
        </div>
      </div>
    </div>
  );
}
