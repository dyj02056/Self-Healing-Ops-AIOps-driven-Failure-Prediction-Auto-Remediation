import pytest
from selfheal.alerts import Alert, to_alertmanager_payload
from selfheal.remediation import DryRunExecutor, Guard, remediate
from selfheal.rulebook import CONFIG_DIR, load_rulebook, match

RULES = load_rulebook()


def mk(name="DiskWillFillIn4h", inst="web-01:/var", **labels):
    return Alert(name, "warning", inst, "server", 100, "s", 1.0, labels)


def test_rulebook_covers_every_detector_alert():
    names = {r.alertname for r in RULES}
    assert {"DiskWillFillIn4h", "ServiceDown", "LinkFlapping", "LatencyDegrading", "PodOOMKilled",
            "PodCrashLooping", "SSHBruteForce", "FalcoContainerAnomaly", "AnomalyDetected"} <= names


def test_every_rule_playbook_exists():
    for r in RULES:
        assert (CONFIG_DIR / r.playbook).is_file()


def test_unsupported_condition_rejected(tmp_path):
    f = tmp_path / "rb.yml"
    f.write_text("- name: x\n  rules:\n    - name: bad\n      condition: event.foo == 1\n      action: {run_playbook: {name: a.yml}}\n")
    with pytest.raises(ValueError):
        load_rulebook(f)


def test_match_and_render_vars():
    a = mk("SSHBruteForce", "bastion-01", src_ip="45.148.10.12")
    r = match(RULES, a)
    assert r.playbook.endswith("block_ip.yml") and r.render_vars(a) == {"src_ip": "45.148.10.12"}
    assert match(RULES, mk("Nope")) is None


def test_dry_run_records_command_and_primitive():
    ex = DryRunExecutor()
    a = mk("SSHBruteForce", "bastion-01", src_ip="45.148.10.12")
    res = remediate(match(RULES, a), a, 101, Guard(), ex)
    assert res.status == "executed" and ex.log == [res.command]
    assert "nft add element inet filter blocklist { 45.148.10.12 timeout 1h }" == res.primitive


def test_primitives_for_k8s_and_services():
    for alert, expect in [(mk("PodOOMKilled", "prod/checkout-7c9d"), "argocd app rollback checkout"),
                          (mk("ServiceDown", "web-01:nginx"), "systemctl restart nginx"),
                          (mk("FalcoContainerAnomaly", "prod/web-6d4c"), "kubectl -n prod label pod web-6d4c")]:
        res = remediate(match(RULES, alert), alert, 5, Guard(), DryRunExecutor())
        assert expect in res.primitive


@pytest.mark.parametrize("ip", ["10.1.2.3", "192.168.0.9", "127.0.0.1", "not-an-ip"])
def test_guard_refuses_protected_or_invalid_ip(ip):
    a = mk("SSHBruteForce", "bastion-01", src_ip=ip)
    res = remediate(match(RULES, a), a, 5, Guard(), DryRunExecutor())
    assert res.status == "skipped"


def test_guard_cooldown_and_hourly_cap():
    g, ex = Guard(cooldown_min=15, max_per_hour=2), DryRunExecutor()
    a = mk()
    r = match(RULES, a)
    assert remediate(r, a, 10, g, ex).status == "executed"
    assert remediate(r, a, 20, g, ex).reason == "쿨다운 중"
    assert remediate(r, a, 30, g, ex).status == "executed"
    assert "최대" in remediate(r, a, 50, g, ex).reason
    assert remediate(r, a, 200, g, ex).status == "executed"


def test_guard_blocks_playbook_outside_allowlist(tmp_path):
    a = mk()
    res = remediate(match(RULES, a), a, 1, Guard(config_dir=tmp_path), DryRunExecutor())
    assert res.status == "skipped" and "allowlist" in res.reason


def test_alertmanager_payload_shape():
    p = to_alertmanager_payload(mk("ServiceDown"))
    assert p["version"] == "4" and p["alerts"][0]["labels"]["alertname"] == "ServiceDown" and p["status"] == "firing"


@pytest.mark.parametrize("ip", ["::ffff:10.0.0.1", "169.254.1.1", "0.0.0.0", "224.0.0.1", "::1", "fe80::1", "172.20.0.5"])
def test_guard_blocks_more_protected_ranges(ip):
    a = mk("SSHBruteForce", "bastion-01", src_ip=ip)
    assert remediate(match(RULES, a), a, 5, Guard(), DryRunExecutor()).status == "skipped"


def test_guard_rejects_unsafe_label_values_and_missing_ip():
    bad = mk("DiskWillFillIn4h", "*:x --flag")
    assert "허용되지 않는" in remediate(match(RULES, bad), bad, 5, Guard(), DryRunExecutor()).reason
    ssh = mk("SSHBruteForce", "bastion-01")
    assert remediate(match(RULES, ssh), ssh, 5, Guard(), DryRunExecutor()).reason == "src_ip 없음"
    inj = mk("SSHBruteForce", "bastion-01", src_ip="1.2.3.4 } drop")
    assert remediate(match(RULES, inj), inj, 5, Guard(), DryRunExecutor()).status == "skipped"


def test_command_is_argv_safe_json_vars():
    a = mk()
    res = remediate(match(RULES, a), a, 5, Guard(), DryRunExecutor())
    assert res.command.startswith("ansible-playbook playbooks/disk_cleanup.yml -e ") and "target" in res.command


def test_cooldown_capped_and_global_cap():
    assert Guard(cooldown_min=500).cooldown == 60
    g, ex = Guard(max_per_hour=1), DryRunExecutor()
    for n in range(3):
        a = mk(inst=f"h{n}:/v")
        assert remediate(match(RULES, a), a, 10 + n, g, ex).status == "executed"
    a = mk(inst="h9:/v")
    assert "전체" in remediate(match(RULES, a), a, 20, g, ex).reason
