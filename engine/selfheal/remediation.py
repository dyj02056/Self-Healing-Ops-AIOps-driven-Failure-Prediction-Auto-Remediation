"""Remediation executor with safety guards. Default executor is dry-run (records the command only)."""
from __future__ import annotations

import ipaddress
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
PROTECTED_NETS = [ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "127.0.0.0/8")]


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
        self.cooldown, self.cap, self.dir = cooldown_min, max_per_hour, config_dir
        self.history: list[tuple[str, str, int]] = []

    def check(self, rule: Rule, alert: Alert, t: int, vars_: dict) -> str | None:
        if not (self.dir / rule.playbook).is_file():
            return f"allowlist 위반: {rule.playbook} 없음"
        ip = vars_.get("src_ip")
        if ip:
            try:
                addr = ipaddress.ip_address(ip)
            except ValueError:
                return f"잘못된 IP: {ip}"
            if any(addr in n for n in PROTECTED_NETS):
                return f"보호 대역 IP 차단 금지: {ip}"
        key = (alert.alertname, alert.instance)
        recent = [h for h in self.history if h[2] > t - 60 and h[1] == alert.instance]
        if any((h[0], h[1]) == key and h[2] > t - self.cooldown for h in recent):
            return "쿨다운 중"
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
    extra = " ".join(f"-e {k}={v}" for k, v in vars_.items())
    cmd = f"ansible-playbook {rule.playbook} {extra}".strip()
    prim = _primitive(rule, vars_)
    if reason:
        return ActionResult("skipped", rule.playbook, cmd, prim, reason, t)
    executor.run(cmd)
    guard.record(alert, t)
    return ActionResult("executed", rule.playbook, cmd, prim, "dry-run" if isinstance(executor, DryRunExecutor) else "실행", t)
