import type { Incident } from "@/lib/types";
import { DOMAIN_META } from "@/lib/meta";

export function MttrBars({ incidents, manual }: { incidents: Incident[]; manual: number }) {
  const rowH = 30, W = 760, L = 210, H = incidents.length * rowH + 28;
  const sx = (v: number) => L + (v / manual) * (W - L - 50);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="자동 복구 시간과 수동 복구 시간 비교">
      {incidents.map((i, n) => {
        const y = n * rowH + 8;
        const auto = i.mttr_auto_min ?? 0;
        return (
          <g key={i.id}>
            <text x={L - 10} y={y + 14} textAnchor="end" fontSize="11.5" fill="#e6ebf7">{i.title.length > 16 ? i.title.slice(0, 15) + "…" : i.title}</text>
            <rect x={L} y={y} width={sx(manual) - L} height="9" rx="4" fill="#24304f" />
            <rect x={L} y={y + 12} width={Math.max(4, sx(auto) - L)} height="9" rx="4" fill={DOMAIN_META[i.domain].color} />
            <text x={sx(auto) + 6} y={y + 20} fontSize="10.5" fill="#93a0bf">{auto}분</text>
          </g>
        );
      })}
      <text x={sx(manual)} y={H - 6} textAnchor="end" fontSize="10.5" fill="#93a0bf">회색 = 수동 대응 가정 {manual}분</text>
    </svg>
  );
}
