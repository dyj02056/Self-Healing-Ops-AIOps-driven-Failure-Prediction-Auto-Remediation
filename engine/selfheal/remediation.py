"""Remediation executor with safety guards. Default executor is dry-run (records the command only)."""
from __future__ import annotations

import ipaddress
import json
import re
import shlex
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Protocol

from .alerts import Alert
from .rulebook import CONFIG_DIR, Rule

# What each playbook ultimately runs (shown in reports; mirrors configs/playbooks/*.yml)
PRIMITIVES = {
    "playbooks/disk_cleanup.yml": "journalctl --vacuum-size=500M && logrotate -f /etc/logrotate.conf",
    "playbooks/service_restart.yml": "systemctl restart <svc>",
    "playbooks/interface_reset.yml": "interface <ifname>: shutdown; sleep 5; no shutdown",
    "playbooks/route_failover.yml": "vtysh -c 'interface eth0' -c 'ip ospf cost 1000'",
    "playbooks/k8s_rollback.yml": "argocd app rollback <app> --prune",
    "playbooks/block_ip.yml": "nft add element inet filter blocklist { <src_ip> timeout 1h }",
    "playbooks/isolate_pod.yml": "kubectl -n <ns> label pod <pod> quarantine=true --overwrite",
    "playbooks/scale_out.yml": "kubectl scale deployment/<target> --replicas=4",
}
SAFE_VALUE = re.compile(r"^[A-Za-z0-9_.:/-]+$")  # labels flow into playbook vars: no spaces, quotes or globs


def is_protected_ip(addr) -> bool:
    addr = getattr(addr, "ipv4_mapped", None) or addr  # ::ffff:10.0.0.1 must be treated as 10.0.0.1
    return (addr.is_private or addr.is_loopback or addr.is_link_local or addr.is_multicast
            or addr.is_unspecified or addr.is_reserved)


@dataclass
class ActionResult:
    status: str  # executed | skipped
    playbook: str
    command: str
    primitive: str
    reason: str
    t: int

    def to_dict(self) -> dict:
        return asdict(self)


class Executor(Protocol):
    def run(self, command: str) -> bool: ...


class DryRunExecutor:
    def __init__(self):
        self.log: list[str] = []

    def run(self, command: str) -> bool:
        self.log.append(command)
        return True


class Guard:
    """allowlist (playbook must exist in configs/), cooldown per (alert, instance), hourly cap, protected IPs."""

    def __init__(self, cooldown_min: int = 15, max_per_hour: int = 3, config_dir: Path = CONFIG_DIR):
        self.cooldown, self.cap, self.dir = min(cooldown_min, 60), max_per_hour, config_dir  # history window is 60 min
        self.history: list[tuple[str, str, int]] = []

    def check(self, rule: Rule, alert: Alert, t: int, vars_: dict) -> str | None:
        if not (self.dir / rule.playbook).is_file():
            return f"allowlist 위반: {rule.playbook} 없음"
        if rule.playbook.endswith("block_ip.yml") and not vars_.get("src_ip"):
            return "src_ip 없음"
        for k, v in vars_.items():
            if not SAFE_VALUE.match(str(v)):
                return f"허용되지 않는 문자가 포함된 값: {k}"
        ip = vars_.get("src_ip")
        if ip:
            try:
                addr = ipaddress.ip_address(ip)
            except ValueError:
                return f"잘못된 IP: {ip}"
            if is_protected_ip(addr):
                return f"보호 대역 IP 차단 금지: {ip}"
        key = (alert.alertname, alert.instance)
        recent = [h for h in self.history if h[2] > t - 60 and h[1] == alert.instance]
        if any((h[0], h[1]) == key and h[2] > t - self.cooldown for h in recent):
            return "쿨다운 중"
        if len([h for h in self.history if h[2] > t - 60]) >= self.cap * 3:
            return "전체 시간당 상한 초과"
        if len(recent) >= self.cap:
            return f"인스턴스당 시간당 최대 {self.cap}회 초과"
        return None

    def record(self, alert: Alert, t: int):
        self.history.append((alert.alertname, alert.instance, t))


def _primitive(rule: Rule, vars_: dict) -> str:
    target = vars_.get("target", "")
    ns, _, pod = target.partition("/")
    _, _, sub = target.partition(":")
    values = {"svc": sub, "ifname": sub, "ns": ns, "pod": pod, "app": pod.rsplit("-", 1)[0] if pod else target,
              "src_ip": vars_.get("src_ip", ""), "target": target}
    out = PRIMITIVES[rule.playbook]
    for k, v in values.items():
        out = out.replace(f"<{k}>", v)
    return out


def remediate(rule: Rule, alert: Alert, t: int, guard: Guard, executor: Executor) -> ActionResult:
    vars_ = rule.render_vars(alert)
    reason = guard.check(rule, alert, t, vars_)
    argv = ["ansible-playbook", rule.playbook] + (["-e", json.dumps(vars_, ensure_ascii=False)] if vars_ else [])
    cmd = shlex.join(argv)  # argv-safe; a real executor must use this list, never a shell string
    prim = _primitive(rule, vars_)
    if reason:
        return ActionResult("skipped", rule.playbook, cmd, prim, reason, t)
    executor.run(cmd)
    guard.record(alert, t)
    return ActionResult("executed", rule.playbook, cmd, prim, "dry-run" if isinstance(executor, DryRunExecutor) else "실행", t)
