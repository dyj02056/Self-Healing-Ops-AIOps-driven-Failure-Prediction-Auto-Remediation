import pytest
from selfheal.detectors import predict_linear, first_alert, IsolationForestDetector
from selfheal.simulator import build_scenarios

SC = {s.id: s for s in build_scenarios()}


def test_predict_linear_matches_slope():
    assert predict_linear([0, 1, 2, 3], 10) == pytest.approx(13.0)
    assert predict_linear([5], 3) == 5


def test_predict_linear_empty_nan():
    import math
    assert math.isnan(predict_linear([], 1))


def test_disk_alert_fires_well_before_full():
    s = SC["server_disk"]
    a = first_alert(s)
    assert a.alertname == "DiskWillFillIn4h"
    assert s.fail_t - a.t >= 120  # >= 2h lead time


def test_service_down_fires_after_two_samples():
    a = first_alert(SC["server_service_down"])
    assert a.t == 301


def test_flap_fires_before_hard_down():
    s = SC["network_link_flap"]
    assert first_alert(s).t < s.fail_t


def test_latency_predicted_before_slo_breach():
    s = SC["network_latency"]
    a = first_alert(s)
    assert a.t < s.fail_t and a.t > s.fault_t


def test_k8s_and_security_alerts():
    assert first_alert(SC["k8s_oomkilled"]).alertname == "PodOOMKilled"
    assert first_alert(SC["k8s_crashloop"]).alertname == "PodCrashLooping"
    a = first_alert(SC["security_ssh_bruteforce"])
    assert a.labels["src_ip"] == "45.148.10.12" and a.t == 220
    assert first_alert(SC["security_container_anomaly"]).alertname == "FalcoContainerAnomaly"


def test_isolation_forest_no_false_positive_then_detects():
    s = SC["ai_anomaly"]
    det = IsolationForestDetector(s)
    assert all(det(s, t) is None for t in range(200, 380))
    a = first_alert(s, det)
    assert a and 380 <= a.t <= 395


def test_no_alert_on_healthy_series():
    s = build_scenarios()[0]
    s.series["disk_used_pct"] = [50.0] * len(s.series["disk_used_pct"])
    assert first_alert(s) is None
