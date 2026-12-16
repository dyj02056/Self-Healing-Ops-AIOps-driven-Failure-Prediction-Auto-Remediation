import { ArrowRight, Eye, Zap } from "lucide-react";
import { DOMAIN_META } from "@/lib/meta";
import { DomainIcon } from "./Icons";
import type { Domain, Incident } from "@/lib/types";

export function Domains({ incidents }: { incidents: Incident[] }) {
  return (
    <div className="grid domains">
      {(Object.keys(DOMAIN_META) as Domain[]).map((d) => {
        const m = DOMAIN_META[d];
        const list = incidents.filter((i) => i.domain === d);
        const ok = list.filter((i) => i.resolved).length;
        return (
          <div className="card domain" key={d} style={{ ["--c" as string]: m.color }}>
            <div className="hd"><span className="ic"><DomainIcon d={d} size={20} /></span>{m.label}<span className="tag ok" style={{ marginLeft: "auto" }}>{ok}/{list.length} 복구</span></div>
            <div className="row"><Eye size={14} aria-hidden />{m.flow[0]}</div>
            <div className="row"><ArrowRight size={14} aria-hidden /><Zap size={14} aria-hidden />{m.flow[1]}</div>
            <div className="chips">{m.tools.map((t) => <span className="chip" key={t}>{t}</span>)}</div>
          </div>
        );
      })}
    </div>
  );
}
