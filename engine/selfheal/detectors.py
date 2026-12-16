"""Detectors: Prometheus-style predict_linear, threshold rules, and Isolation Forest."""
from __future__ import annotations

import numpy as np
from sklearn.ensemble import IsolationForest

from .alerts import Alert
from .simulator import Scenario


def predict_linear(values, horizon_min: float) -> float:
    """Same idea as PromQL predict_linear(): least-squares fit, value `horizon_min` after the last sample."""
    y = np.asarray(values, dtype=float)
    if len(y) < 2:
        return float(y[-1]) if len(y) else float("nan")
    x = np.arange(len(y))
    slope, intercept = np.polyfit(x, y, 1)
    return float(intercept + slope * (len(y) - 1 + horizon_min))


def _a(sc: Scenario, t: int, name: str, sev: str, summary: str, value=None, **labels) -> Alert:
    return Alert(name, sev, sc.instance, sc.domain, t, summary, value, labels)


def d_disk(sc, t):
    w = sc.series["disk_used_pct"][max(0, t - 29): t + 1]
    if len(w) < 10:
        return None
    p = predict_linear(w, 240)
    if p >= 100 and w[-1] < 100:
        return _a(sc, t, "DiskWillFillIn4h", "warning",
                  f"{sc.instance} 디스크가 4시간 내 가득 찰 것으로 예측 (현재 {w[-1]:.1f}%)", round(p, 1))


def d_service(sc, t):
    if t >= 1 and all(v == 0 for v in sc.series["up"][t - 1: t + 1]):
        return _a(sc, t, "ServiceDown", "critical", f"{sc.instance} 서비스 응답 없음 (2분 연속)", 0)


def d_flap(sc, t):
    v = sc.series["if_flaps_5m"][t]
    if v >= 3:
        return _a(sc, t, "LinkFlapping", "warning", f"{sc.instance} 5분간 링크 상태 {v:.0f}회 변경", v)


def d_latency(sc, t):
    s = sc.series["latency_ms"]
    base = float(np.median(s[:100]))
    w = s[max(0, t - 19): t + 1]
    if len(w) >= 10 and s[t] > 2 * base and predict_linear(w, 60) >= 80:
        return _a(sc, t, "LatencyDegrading", "warning",
                  f"{sc.instance} 지연 {s[t]:.0f}ms, 1시간 내 SLO(80ms) 초과 예측", round(predict_linear(w, 60), 1))


def d_oom(sc, t):
    if sc.series["oom_killed"][t] == 1:
        return _a(sc, t, "PodOOMKilled", "critical", f"{sc.instance} 컨테이너 OOMKilled 발생", sc.series["restarts"][t])


def d_crash(sc, t):
    s = sc.series["crashloop"]
    if t >= 1 and s[t] == 1 and s[t - 1] == 1:
        return _a(sc, t, "PodCrashLooping", "critical", f"{sc.instance} CrashLoopBackOff", sc.series["restarts"][t])


def d_ssh(sc, t):
    v = sc.series["ssh_failed_per_min"][t]
    if v >= 20:
        ip = sc.meta["src_ip"]
        return _a(sc, t, "SSHBruteForce", "critical", f"{ip} 에서 SSH 로그인 실패 {v:.0f}회/분", v, src_ip=ip)


def d_falco(sc, t):
    if sc.series["falco_alerts"][t] == 1:
        return _a(sc, t, "FalcoContainerAnomaly", "critical",
                  f"{sc.instance} Falco: {sc.meta['rule']}", 1, rule=sc.meta["rule"])


class IsolationForestDetector:
    """Multivariate anomaly detection; trained on the first `train_n` minutes (assumed healthy)."""
    FEATURES = ("cpu_pct", "mem_pct", "latency_ms", "error_pct")

    def __init__(self, sc: Scenario, train_n: int = 200, consecutive: int = 3, seed: int = 0):
        X = np.column_stack([sc.series[f] for f in self.FEATURES])
        self.model = IsolationForest(n_estimators=100, contamination=0.01, random_state=seed).fit(X[:train_n])
        self.scores = self.model.decision_function(X)
        self.threshold = float(np.min(self.scores[:train_n])) - 0.02
        self.consecutive = consecutive
        self.train_n = train_n

    def __call__(self, sc, t):
        if t < self.train_n + self.consecutive:
            return None
        w = self.scores[t - self.consecutive + 1: t + 1]
        if (w < self.threshold).all():
            return _a(sc, t, "AnomalyDetected", "warning",
                      f"{sc.instance} 다변량 이상 점수 {self.scores[t]:.3f} (임계 {self.threshold:.3f})", round(float(self.scores[t]), 3))


def detector_for(sc: Scenario):
    table = {"server_disk": d_disk, "server_service_down": d_service, "network_link_flap": d_flap,
             "network_latency": d_latency, "k8s_oomkilled": d_oom, "k8s_crashloop": d_crash,
             "security_ssh_bruteforce": d_ssh, "security_container_anomaly": d_falco}
    return IsolationForestDetector(sc) if sc.id == "ai_anomaly" else table[sc.id]


def first_alert(sc: Scenario, det=None) -> Alert | None:
    """Replay the stream minute by minute and return the first alert that fires."""
    det = det or detector_for(sc)
    n = len(next(iter(sc.series.values())))
    for t in range(n):
        a = det(sc, t)
        if a:
            return a
    return None
