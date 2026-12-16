"""Deterministic fault simulator: generates 1-minute metric/event streams for 9 scenarios."""
from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np

N = 480  # 8 hours at 1 sample/minute
DOMAINS = ("network", "server", "kubernetes", "security", "ai")


@dataclass
class Scenario:
    id: str
    domain: str
    title: str
    instance: str
    series: dict[str, list[float]]
    fail_t: int | None          # minute when the outage/SLO breach would occur without action
    fault_t: int                # minute when the first symptom starts
    recovery_min: int           # minutes for the remediation to take effect
    events: list[dict] = field(default_factory=list)  # discrete log/security events
    meta: dict = field(default_factory=dict)

    def heal(self, action_t: int) -> dict[str, list[float]]:
        """Return the series as it would look after remediation at action_t."""
        return _HEALERS[self.id](self, action_t)


def _noise(rng, n, s):
    return rng.normal(0, s, n)


def disk(rng) -> Scenario:
    t = np.arange(N)
    used = np.clip(55 + 0.11 * t + _noise(rng, N, 0.15), 0, 100)
    fail = int(np.argmax(used >= 100)) if (used >= 100).any() else None
    used = np.minimum(used, 100.0)
    return Scenario("server_disk", "server", "디스크 고갈 예측", "web-01:/var",
                    {"disk_used_pct": used.round(2).tolist()}, fail, 60, 2,
                    meta={"slope_pct_per_min": 0.11})


def service(rng) -> Scenario:
    up = np.ones(N)
    up[300:] = 0
    err = np.clip(0.2 + _noise(rng, N, 0.05), 0, None)
    err[300:] = 100
    return Scenario("server_service_down", "server", "서비스 다운", "web-01:nginx",
                    {"up": up.tolist(), "http_5xx_pct": err.round(2).tolist()}, 300, 300, 1)


def flap(rng) -> Scenario:
    changes = np.zeros(N)
    changes[200:] = np.clip(5 + _noise(rng, N - 200, 0.8), 3.5, None)
    changes += np.where(rng.random(N) < 0.01, 1, 0)
    up = np.ones(N)
    up[260:] = 0
    return Scenario("network_link_flap", "network", "링크 플랩", "core-sw1:Gi0/1",
                    {"if_flaps_5m": changes.round(1).tolist(), "if_oper_up": up.tolist()}, 260, 200, 1)


def latency(rng) -> Scenario:
    lat = 12 + _noise(rng, N, 0.6)
    lat[250:] += 0.4 * np.arange(N - 250)
    lat = np.clip(lat, 1, None)
    fail = int(np.argmax(lat >= 80))
    lat = np.minimum(lat, 200)
    return Scenario("network_latency", "network", "지연 증가", "wan-r1->dc-r2",
                    {"latency_ms": lat.round(2).tolist()}, fail, 250, 2)


def oom(rng) -> Scenario:
    mem = np.clip(0.55 + 0.0012 * np.arange(N) + _noise(rng, N, 0.01), 0, 1.0)
    mem[300:] = np.clip(mem[300:] + 0.1, 0, 1.0)
    reason = np.zeros(N)
    reason[330:] = 1  # OOMKilled terminations
    restarts = np.zeros(N)
    restarts[330:] = np.arange(N - 330) // 6 + 1
    return Scenario("k8s_oomkilled", "kubernetes", "OOMKilled", "prod/checkout-7c9d",
                    {"mem_ratio": mem.round(3).tolist(), "oom_killed": reason.tolist(),
                     "restarts": restarts.tolist()}, 330, 300, 2)


def crashloop(rng) -> Scenario:
    waiting = np.zeros(N)
    waiting[340:] = 1
    restarts = np.zeros(N)
    restarts[340:] = np.arange(N - 340) // 3 + 1
    return Scenario("k8s_crashloop", "kubernetes", "CrashLoopBackOff", "prod/payments-5b8f",
                    {"crashloop": waiting.tolist(), "restarts": restarts.tolist()}, 340, 340, 2)


def ssh(rng) -> Scenario:
    fails = np.maximum(0, np.round(rng.poisson(0.3, N))).astype(float)
    fails[220:] = 40 + rng.integers(-5, 6, N - 220)
    return Scenario("security_ssh_bruteforce", "security", "SSH 무차별 대입", "bastion-01",
                    {"ssh_failed_per_min": fails.tolist()}, None, 220, 1,
                    meta={"src_ip": "203.0.113.45"})


def falco(rng) -> Scenario:
    anomaly = np.zeros(N)
    anomaly[350:] = 1
    sc = Scenario("security_container_anomaly", "security", "컨테이너 이상 행위(Falco)", "prod/web-6d4c",
                  {"falco_alerts": anomaly.tolist()}, None, 350, 1,
                  meta={"rule": "Terminal shell in container", "priority": "Critical"})
    sc.events = [{"t": 350, "rule": "Terminal shell in container", "container": "web-6d4c", "user": "root"}]
    return sc


def anomaly(rng) -> Scenario:
    cpu = np.clip(35 + _noise(rng, N, 3), 0, 100)
    mem = np.clip(55 + _noise(rng, N, 2), 0, 100)
    lat = np.clip(120 + _noise(rng, N, 8), 0, None)
    err = np.clip(0.5 + _noise(rng, N, 0.15), 0, None)
    cpu[380:410] = 92 + _noise(rng, 30, 2)
    lat[380:410] = 520 + _noise(rng, 30, 30)
    err[380:410] = 6 + _noise(rng, 30, 0.8)
    return Scenario("ai_anomaly", "ai", "다변량 이상 탐지(Isolation Forest)", "api-gateway",
                    {"cpu_pct": cpu.round(2).tolist(), "mem_pct": mem.round(2).tolist(),
                     "latency_ms": lat.round(1).tolist(), "error_pct": err.round(2).tolist()},
                    390, 380, 2)


def _after(series: list[float], t: int, f) -> list[float]:
    out = list(series)
    for i in range(t, len(out)):
        out[i] = round(float(f(i - t, out[i])), 3)
    return out


def _heal_disk(sc, t):
    base = sc.series["disk_used_pct"]
    # cleanup frees 35 points, growth continues slowly (logrotate + tmp purge cap the rate)
    new = _after(base, t + sc.recovery_min, lambda k, v: min(100, base[t] - 35 + 0.02 * k))
    return {"disk_used_pct": new}


def _heal_const(name, value):
    def f(sc, t):
        return {name: _after(sc.series[name], t + sc.recovery_min, lambda k, v: value)}
    return f


def _heal_multi(spec):
    def f(sc, t):
        return {n: _after(sc.series[n], t + sc.recovery_min, lambda k, v, val=val: val) for n, val in spec.items()}
    return f


def _heal_latency(sc, t):
    s = sc.series["latency_ms"]
    return {"latency_ms": _after(s, t + sc.recovery_min, lambda k, v: max(12.0, s[t] * 0.2 + 12 * min(k, 5) / 5 * 0.8))}


def _heal_oom(sc, t):
    t0 = t + sc.recovery_min
    return {"mem_ratio": _after(sc.series["mem_ratio"], t0, lambda k, v: 0.5),
            "oom_killed": _after(sc.series["oom_killed"], t0, lambda k, v: 0),
            "restarts": _after(sc.series["restarts"], t0, lambda k, v: sc.series["restarts"][t0])}


def _heal_crash(sc, t):
    t0 = t + sc.recovery_min
    return {"crashloop": _after(sc.series["crashloop"], t0, lambda k, v: 0),
            "restarts": _after(sc.series["restarts"], t0, lambda k, v: sc.series["restarts"][t0])}


def _heal_anomaly(sc, t):
    t0 = t + sc.recovery_min
    base = {"cpu_pct": 35, "mem_pct": 55, "latency_ms": 120, "error_pct": 0.5}
    return {n: _after(sc.series[n], t0, lambda k, v, b=b: b + (v - b) * max(0.0, 1 - (k + 1) / 3)) for n, b in base.items()}


_HEALERS = {
    "server_disk": _heal_disk,
    "server_service_down": _heal_multi({"up": 1, "http_5xx_pct": 0.2}),
    "network_link_flap": _heal_multi({"if_flaps_5m": 0, "if_oper_up": 1}),
    "network_latency": _heal_latency,
    "k8s_oomkilled": _heal_oom,
    "k8s_crashloop": _heal_crash,
    "security_ssh_bruteforce": _heal_const("ssh_failed_per_min", 0),
    "security_container_anomaly": _heal_const("falco_alerts", 0),
    "ai_anomaly": _heal_anomaly,
}

_BUILDERS = (disk, service, flap, latency, oom, crashloop, ssh, falco, anomaly)


def build_scenarios(seed: int = 42) -> list[Scenario]:
    rng = np.random.default_rng(seed)
    return [b(rng) for b in _BUILDERS]
