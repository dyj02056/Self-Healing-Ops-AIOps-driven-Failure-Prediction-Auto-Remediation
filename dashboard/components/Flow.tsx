import { Activity, BellRing, Workflow, Wrench, FileBarChart, ChevronRight } from "lucide-react";

const NODES = [
  { i: Activity, c: "#38bdf8", t: "수집·탐지", s: "Prometheus · Loki · Wazuh · Falco" },
  { i: BellRing, c: "#fbbf24", t: "알림 라우팅", s: "Alertmanager webhook" },
  { i: Workflow, c: "#a78bfa", t: "룰 매칭", s: "Event-Driven Ansible 룰북" },
  { i: Wrench, c: "#34d399", t: "자동 조치", s: "Ansible · nftables · Argo CD" },
  { i: FileBarChart, c: "#fb7185", t: "결과 리포트", s: "KPI · RCA 초안(LLM)" },
];

export function Flow() {
  return (
    <div className="flow" role="list" aria-label="처리 흐름">
      {NODES.map((n, idx) => (
        <div key={n.t} style={{ display: "contents" }}>
          <div className="node" role="listitem">
            <div className="ic"><n.i size={22} color={n.c} aria-hidden /></div>
            <b>{idx + 1}. {n.t}</b>
            <span>{n.s}</span>
          </div>
          {idx < NODES.length - 1 && <div className="arrow" aria-hidden><ChevronRight /></div>}
        </div>
      ))}
    </div>
  );
}
