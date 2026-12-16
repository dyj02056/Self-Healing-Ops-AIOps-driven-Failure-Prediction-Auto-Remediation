"""CLI: python -m selfheal run --out ../dashboard/public/data/simulation.json --md ../docs/report.md"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pipeline import run_all


def to_markdown(rep: dict) -> str:
    k = rep["kpi"]
    lines = ["# Self-Healing Ops 시뮬레이션 리포트", "",
             f"- 사건 {k['incidents']}건 / 탐지 {k['detected']}건 / 자동 복구 {k['auto_resolved']}건 / 예측 탐지 {k['predictive']}건",
             f"- 평균 예측 선행 시간 {k['avg_lead_time_min']}분, 평균 자동 MTTR {k['avg_mttr_auto_min']}분 (수동 기준 {k['mttr_manual_min']}분 가정)", "",
             "| 분야 | 장애 | 탐지(분) | 선행(분) | 조치 | 상태 | RCA |", "|---|---|---|---|---|---|---|"]
    for i in rep["incidents"]:
        act = i.get("action") or {}
        lines.append(f"| {i['domain']} | {i['title']} | {i.get('detect_t', '-')} | {i.get('lead_time_min') or '-'} | "
                     f"`{act.get('playbook', '-')}` | {'✅ 복구' if i['resolved'] else '⚠ 미해결'} | {i.get('rca', {}).get('cause', '-')} |")
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="selfheal")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="run all simulated scenarios")
    r.add_argument("--seed", type=int, default=42)
    r.add_argument("--out", type=Path, help="write JSON report")
    r.add_argument("--md", type=Path, help="write Markdown report")
    a = p.parse_args(argv)
    try:
        rep = run_all(a.seed)
        for path, text in ((a.out, json.dumps(rep, ensure_ascii=False)), (a.md, to_markdown(rep))):
            if path:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
    except OSError as e:
        print(f"error: {e}")
        return 1
    k = rep["kpi"]
    print(f"incidents={k['incidents']} resolved={k['auto_resolved']} predictive={k['predictive']} mttr={k['avg_mttr_auto_min']}m")
    return 0
