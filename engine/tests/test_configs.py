import yaml
from selfheal.rulebook import CONFIG_DIR


def test_all_yaml_configs_parse():
    files = [f for f in CONFIG_DIR.rglob("*.yml")]
    assert len(files) >= 14
    for f in files:
        assert yaml.safe_load(f.read_text(encoding="utf-8")) is not None, f


def test_prometheus_rules_use_predict_linear_and_alert_names_match_rulebook():
    from selfheal.rulebook import load_rulebook
    rules = yaml.safe_load((CONFIG_DIR / "prometheus/rules.yml").read_text())
    alerts = {r["alert"]: r for g in rules["groups"] for r in g["rules"]}
    assert "predict_linear" in alerts["DiskWillFillIn4h"]["expr"]
    names = {r.alertname for r in load_rulebook()}
    assert set(alerts) <= names


def test_security_configs_present():
    assert "blocklist" in (CONFIG_DIR / "nftables/blocklist.nft").read_text()
    assert "5712" in (CONFIG_DIR / "wazuh/active-response.xml").read_text()
