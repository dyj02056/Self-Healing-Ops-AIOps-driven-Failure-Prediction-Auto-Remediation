"""End-to-end flow: simulated telemetry -> detector -> Alertmanager payload -> EDA rulebook -> remediation -> report."""
from __future__ import annotations

from . import rca
from .alerts import to_alertmanager_payload
from .detectors import detector_for, first_alert
from .remediation import DryRunExecutor, Guard, remediate
from .rulebook import load_rulebook, match
from .simulator import build_scenarios

MANUAL_MTTR_MIN = 30   # assumption: typical manual detect+respond time, used for comparison only
ACTION_LATENCY_MIN = 1  # webhook + EDA run


def _down(s, step=2):
    return {k: v[::step] for k, v in s.items()}


def run_scenario(sc, rules, guard, executor, env=None) -> dict:
    alert = first_alert(sc, detector_for(sc))
    base = {"id": sc.id, "domain": sc.domain, "title": sc.title, "instance": sc.instance,
            "fault_t": sc.fault_t, "fail_t": sc.fail_t, "step": 2, "series": _down(sc.series)}
    if alert is None:
        return {**base, "detected": False, "resolved": False}
    rule = match(rules, alert)
    result = remediate(rule, alert, alert.t + ACTION_LATENCY_MIN, guard, executor) if rule else None
    resolved = bool(result and result.status == "executed")
    healed = sc.heal(alert.t + ACTION_LATENCY_MIN) if resolved else sc.series
    lead = (sc.fail_t - alert.t) if sc.fail_t and sc.fail_t > alert.t else None
    recovered_t = alert.t + ACTION_LATENCY_MIN + sc.recovery_min if resolved else None
    # MTTR counts from first symptom to recovery (auto) vs. assumed manual baseline
    return {**base, "detected": True, "resolved": resolved, "alert": alert.to_dict(),
            "alertmanager_payload": to_alertmanager_payload(alert),
            "rule": rule.name if rule else None, "action": result.to_dict() if result else None,
            "detect_t": alert.t, "recovered_t": recovered_t,
            "lead_time_min": lead, "predictive": bool(lead and lead > 0),
            "mttr_auto_min": recovered_t - alert.t if recovered_t else None,
            "mttr_manual_min": MANUAL_MTTR_MIN,
            "prevented_downtime_min": max(0, MANUAL_MTTR_MIN - (recovered_t - alert.t)) if recovered_t else 0,
            "series_after": _down(healed), "rca": rca.analyze(alert, env)}


def run_all(seed: int = 42, env=None) -> dict:
    rules, guard, executor = load_rulebook(), Guard(), DryRunExecutor()
    incidents = [run_scenario(sc, rules, guard, executor, env) for sc in build_scenarios(seed)]
    resolved = [i for i in incidents if i["resolved"]]
    pred = [i for i in incidents if i.get("predictive")]
    kpi = {
        "incidents": len(incidents),
        "detected": sum(i["detected"] for i in incidents),
        "auto_resolved": len(resolved),
        "predictive": len(pred),
        "avg_lead_time_min": round(sum(i["lead_time_min"] for i in pred) / len(pred), 1) if pred else 0,
        "avg_mttr_auto_min": round(sum(i["mttr_auto_min"] for i in resolved) / len(resolved), 1) if resolved else 0,
        "mttr_manual_min": MANUAL_MTTR_MIN,
        "prevented_downtime_min": sum(i["prevented_downtime_min"] for i in incidents),
        "mode": "dry-run",
    }
    return {"seed": seed, "step_min": 2, "kpi": kpi, "incidents": incidents, "commands": executor.log}
