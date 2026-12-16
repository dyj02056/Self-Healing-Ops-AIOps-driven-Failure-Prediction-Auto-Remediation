import { Database, FlaskConical, Workflow, LayoutGrid, Gauge, Search, ListChecks } from "lucide-react";
import { loadReport } from "@/lib/data";
import { Kpis } from "@/components/Kpis";
import { Flow } from "@/components/Flow";
import { Domains } from "@/components/Domains";
import { Explorer } from "@/components/Explorer";
import { MttrBars } from "@/components/MttrBars";

export const dynamic = "force-dynamic";

export default async function Page() {
  const { report, source } = await loadReport();
  const { kpi, incidents } = report;
  return (
    <main className="wrap">
      <header className="top">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src="/logo.svg" alt="" width={52} height={52} />
        <div><h1>Self-Healing Ops</h1><p>AIOps 장애 예측 · 자동 복구 대시보드</p></div>
        <div className="badges">
          <span className="badge"><Database size={13} />데이터 <b>{source === "neon" ? "Neon Postgres" : "정적 시뮬레이션"}</b></span>
          <span className="badge"><FlaskConical size={13} />seed <b>{report.seed}</b></span>
        </div>
      </header>

      <Kpis k={kpi} />
      <h2><Workflow size={18} />처리 흐름</h2>
      <Flow />
      <h2><LayoutGrid size={18} />분야별 감지 → 자동 조치</h2>
      <Domains incidents={incidents} />
      <h2><Search size={18} />사건 탐색 · 감지부터 복구까지</h2>
      <Explorer incidents={incidents} />
      <h2><Gauge size={18} />복구 시간 비교 (자동 vs 수동)</h2>
      <div className="card"><MttrBars incidents={incidents} manual={kpi.mttr_manual_min} /></div>
      <h2><ListChecks size={18} />조치 내역</h2>
      <div className="card tablewrap">
        <table>
          <thead><tr><th>분야</th><th>장애</th><th>탐지</th><th>playbook</th><th>상태</th></tr></thead>
          <tbody>
            {incidents.map((i) => (
              <tr key={i.id}>
                <td>{i.domain}</td><td>{i.title}</td><td>{i.detect_t}분</td>
                <td><code>{i.action?.playbook}</code></td>
                <td><span className={`tag ${i.resolved ? "ok" : "bad"}`}>{i.resolved ? "복구" : "미해결"}</span></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <footer>수동 대응 {kpi.mttr_manual_min}분은 비교용 가정값입니다. 모든 조치는 dry-run으로 명령만 기록합니다.</footer>
    </main>
  );
}
