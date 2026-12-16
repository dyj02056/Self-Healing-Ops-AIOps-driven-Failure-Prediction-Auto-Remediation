import { CheckCircle2, Radar, Timer, Hourglass, ShieldCheck } from "lucide-react";
import type { Kpi } from "@/lib/types";

export function Kpis({ k }: { k: Kpi }) {
  const pct = Math.round((k.auto_resolved / k.incidents) * 100);
  const speedup = k.avg_mttr_auto_min ? Math.round(k.mttr_manual_min / k.avg_mttr_auto_min) : 0;
  const items = [
    { i: <CheckCircle2 size={16} color="#34d399" />, l: "자동 복구", v: `${k.auto_resolved}/${k.incidents}`, s: `${pct}% 사람 개입 없음`, bar: pct, c: "#34d399" },
    { i: <Radar size={16} color="#38bdf8" />, l: "장애 전 예측 탐지", v: `${k.predictive}건`, s: `평균 ${k.avg_lead_time_min}분 먼저 감지`, bar: (k.predictive / k.incidents) * 100, c: "#38bdf8" },
    { i: <Timer size={16} color="#a78bfa" />, l: "평균 복구 시간", v: `${k.avg_mttr_auto_min}분`, s: `수동 ${k.mttr_manual_min}분 가정 대비 약 ${speedup}배 빠름`, bar: (k.avg_mttr_auto_min / k.mttr_manual_min) * 100, c: "#a78bfa" },
    { i: <Hourglass size={16} color="#fbbf24" />, l: "단축된 장애 시간", v: `${k.prevented_downtime_min}분`, s: "수동 대응 대비 합계", bar: 100, c: "#fbbf24" },
    { i: <ShieldCheck size={16} color="#fb7185" />, l: "실행 모드", v: k.mode, s: "허용목록·쿨다운·보호 IP 가드", bar: 100, c: "#fb7185" },
  ];
  return (
    <section className="grid kpis" aria-label="핵심 지표">
      {items.map((it) => (
        <div className="card kpi" key={it.l}>
          <div className="label">{it.i}{it.l}</div>
          <div className="value">{it.v}</div>
          <svg width="100%" height="6" aria-hidden><rect width="100%" height="6" rx="3" fill="#24304f" /><rect width={`${Math.min(100, it.bar)}%`} height="6" rx="3" fill={it.c} /></svg>
          <div className="sub">{it.s}</div>
        </div>
      ))}
    </section>
  );
}
