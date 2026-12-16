import type { Incident } from "@/lib/types";
import { CHART_META, DOMAIN_META } from "@/lib/meta";

const W = 760, H = 270, P = { l: 46, r: 16, t: 52, b: 30 };

export function Chart({ inc }: { inc: Incident }) {
  const meta = CHART_META[inc.id];
  const color = DOMAIN_META[inc.domain].color;
  const before = inc.series[meta.key];
  const after = inc.series_after?.[meta.key];
  const step = inc.step;
  const actT = inc.action?.t ?? inc.detect_t ?? inc.fault_t;
  const endT = Math.max(inc.recovered_t ?? 0, inc.fail_t ?? 0, actT) + 50;
  const t0 = Math.max(0, inc.fault_t - 70), t1 = Math.min(before.length * step - step, endT);
  const idx = (t: number) => Math.round(t / step);
  const range = (arr: number[], a: number, b: number) => arr.slice(idx(a), idx(b) + 1).map((v, i) => [a + i * step, v] as const);
  const all = [...range(before, t0, t1), ...(after ? range(after, t0, t1) : [])].map(([, v]) => v);
  const ymax = Math.max(...all, meta.limit ?? 0) * 1.08 || 1;
  const x = (t: number) => P.l + ((t - t0) / (t1 - t0)) * (W - P.l - P.r);
  const y = (v: number) => H - P.b - (v / ymax) * (H - P.t - P.b);
  const path = (pts: readonly (readonly [number, number])[]) => pts.map(([t, v], i) => `${i ? "L" : "M"}${x(t).toFixed(1)},${y(v).toFixed(1)}`).join(" ");
  const pre = range(before, t0, actT);
  const noAction = range(before, actT, t1);
  const post = after ? range(after, actT, t1) : [];
  const marks: { t: number; label: string; c: string; dash?: string }[] = [
    { t: inc.fault_t, label: "증상 시작", c: "#fbbf24", dash: "3 3" },
    ...(inc.detect_t != null ? [{ t: inc.detect_t, label: "탐지", c: "#38bdf8" }] : []),
    ...(inc.action ? [{ t: inc.action.t, label: "조치", c: "#a78bfa" }] : []),
    ...(inc.recovered_t ? [{ t: inc.recovered_t, label: "복구", c: "#34d399" }] : []),
    ...(inc.fail_t && inc.fail_t <= t1 ? [{ t: inc.fail_t, label: "장애 예상", c: "#fb7185", dash: "5 4" }] : []),
  ].filter((m) => m.t >= t0 && m.t <= t1);
  const sorted = [...marks].sort((p, q) => p.t - q.t);
  const groups: (typeof marks)[] = [];
  for (const m of sorted) {
    const last = groups[groups.length - 1];
    if (last && m.t - last[last.length - 1].t <= 8) last.push(m); else groups.push([m]);
  }
  const ticks = [0, 0.25, 0.5, 0.75, 1].map((f) => f * ymax);
  const fmt = (v: number) => (v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(0) : v.toFixed(1));

  return (
    <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`${inc.title} 지표 차트`} width="100%">
      {ticks.map((v, i) => (
        <g key={i}>
          <line x1={P.l} x2={W - P.r} y1={y(v)} y2={y(v)} stroke="#24304f" strokeWidth="1" />
          <text x={P.l - 6} y={y(v) + 4} textAnchor="end" fontSize="10" fill="#93a0bf">{fmt(v)}</text>
        </g>
      ))}
      {meta.limit != null && (
        <g>
          <line x1={P.l} x2={W - P.r} y1={y(meta.limit)} y2={y(meta.limit)} stroke="#fb7185" strokeDasharray="6 4" strokeWidth="1.2" />
          <text x={W - P.r} y={y(meta.limit) - 4} textAnchor="end" fontSize="10" fill="#fb7185">{meta.limitLabel}</text>
        </g>
      )}
      {noAction.length > 1 && <path d={path(noAction)} fill="none" stroke="#fb7185" strokeWidth="1.8" strokeDasharray="4 4" opacity=".75" />}
      <path d={path(pre)} fill="none" stroke={color} strokeWidth="2.2" />
      {post.length > 1 && <path d={path(post)} fill="none" stroke="#34d399" strokeWidth="2.6" />}
      {marks.map((m) => (
        <line key={m.label} x1={x(m.t)} x2={x(m.t)} y1={P.t - 10} y2={H - P.b} stroke={m.c} strokeWidth="1.3" strokeDasharray={m.dash} />
      ))}
      {groups.map((g, i) => (
        <text key={i} x={x(g[0].t)} y={14 + (i % 2) * 14} textAnchor="middle" fontSize="10.5" fontWeight="600">
          {g.map((m, j) => <tspan key={m.label} fill={m.c}>{j ? " · " : ""}{m.label}</tspan>)}
        </text>
      ))}
      {[t0, (t0 + t1) / 2, t1].map((t, i) => (
        <text key={i} x={x(t)} y={H - 8} textAnchor={i === 0 ? "start" : i === 2 ? "end" : "middle"} fontSize="10" fill="#93a0bf">{Math.round(t)}분</text>
      ))}
    </svg>
  );
}
