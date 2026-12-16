"""Reads the real Event-Driven Ansible rulebook so the engine and production share one source of truth."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .alerts import Alert

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "configs"
_COND = re.compile(r'labels\.alertname\s*==\s*"([^"]+)"')
_TPL = re.compile(r"\{\{\s*event\.payload\.alerts\[0\]\.labels\.(\w+)\s*\}\}")


@dataclass
class Rule:
    name: str
    alertname: str
    playbook: str
    extra_vars: dict = field(default_factory=dict)

    def render_vars(self, alert: Alert) -> dict:
        labels = {"alertname": alert.alertname, "severity": alert.severity,
                  "instance": alert.instance, "domain": alert.domain, **alert.labels}
        return {k: _TPL.sub(lambda m: str(labels.get(m.group(1), "")), str(v)) for k, v in self.extra_vars.items()}


def load_rulebook(path: Path | None = None) -> list[Rule]:
    path = path or CONFIG_DIR / "eda" / "rulebook.yml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    rules: list[Rule] = []
    for rb in data:
        for r in rb.get("rules", []):
            m = _COND.search(r["condition"])
            if not m:
                raise ValueError(f"unsupported condition in rule {r['name']!r}: {r['condition']}")
            pb = r["action"]["run_playbook"]
            rules.append(Rule(r["name"], m.group(1), pb["name"], pb.get("extra_vars", {})))
    return rules


def match(rules: list[Rule], alert: Alert) -> Rule | None:
    return next((r for r in rules if r.alertname == alert.alertname), None)
