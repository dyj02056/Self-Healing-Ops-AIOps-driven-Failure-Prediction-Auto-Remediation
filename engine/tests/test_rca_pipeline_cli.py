import json
import selfheal.rca as rca
from selfheal.alerts import Alert
from selfheal.cli import main, to_markdown
from selfheal.pipeline import run_all

A = Alert("PodOOMKilled", "critical", "prod/x-1", "kubernetes", 5, "oom", 1)


def test_rca_rule_based_without_key():
    r = rca.analyze(A, env={})
    assert r["source"] == "rule-based" and r["next_steps"]


def test_rca_unknown_alert_has_default():
    r = rca.rule_based(Alert("Zzz", "info", "i", "d", 1, "s"))
    assert r["cause"] == "원인 미상"


def test_rca_llm_success(monkeypatch):
    monkeypatch.setattr(rca, "_llm", lambda *a, **k: {"source": "llm", "model": "m", "cause": "c", "summary": "s", "next_steps": ["a"]})
    assert rca.analyze(A, env={"LLM_API_KEY": "k"})["source"] == "llm"


def test_rca_llm_failure_falls_back(monkeypatch):
    def boom(*a, **k):
        raise TimeoutError()
    monkeypatch.setattr(rca, "_llm", boom)
    r = rca.analyze(A, env={"LLM_API_KEY": "k"})
    assert r["source"] == "rule-based" and r["fallback_reason"] == "TimeoutError"


def test_llm_parses_openai_style_response(monkeypatch):
    import io
    body = json.dumps({"choices": [{"message": {"content": json.dumps({"cause": "c", "summary": "s", "next_steps": ["1", "2"]})}}]}).encode()
    monkeypatch.setattr(rca.urllib.request, "urlopen", lambda req, timeout: io.BytesIO(body))
    r = rca._llm(A, "https://api.groq.com/openai/v1", "k", "m")
    assert r["cause"] == "c" and r["model"] == "m"


def test_pipeline_resolves_all_and_predicts():
    rep = run_all()
    k = rep["kpi"]
    assert k["incidents"] == 9 and k["auto_resolved"] == 9 and k["predictive"] >= 4
    assert k["avg_mttr_auto_min"] < k["mttr_manual_min"]
    assert len(rep["commands"]) == 9
    disk = rep["incidents"][0]
    assert disk["lead_time_min"] > 120 and max(disk["series_after"]["disk_used_pct"]) < 100


def test_cli_writes_reports(tmp_path, capsys):
    out, md = tmp_path / "a/s.json", tmp_path / "r.md"
    assert main(["run", "--out", str(out), "--md", str(md)]) == 0
    assert json.loads(out.read_text())["kpi"]["incidents"] == 9
    assert "Self-Healing" in md.read_text() and "resolved=9" in capsys.readouterr().out


def test_cli_reports_os_error(tmp_path, capsys):
    f = tmp_path / "file"
    f.write_text("x")
    assert main(["run", "--out", str(f / "sub" / "x.json")]) == 1


def test_markdown_marks_unresolved():
    rep = run_all()
    rep["incidents"][0]["resolved"] = False
    assert "미해결" in to_markdown(rep)


def test_db_persist_noop_without_dsn(monkeypatch):
    from selfheal.db import persist
    monkeypatch.delenv("DATABASE_URL", raising=False)
    assert persist({}) is None


def test_llm_rejects_non_https():
    import pytest
    with pytest.raises(ValueError):
        rca._llm(A, "http://evil.example/v1", "k", "m")
    assert rca.analyze(A, env={"LLM_API_KEY": "k", "LLM_BASE_URL": "file:///etc/passwd"})["source"] == "rule-based"
