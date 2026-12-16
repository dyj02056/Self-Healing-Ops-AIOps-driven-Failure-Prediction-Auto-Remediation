"""Optional Neon persistence. Requires `pip install psycopg[binary]` and DATABASE_URL; otherwise a no-op."""
from __future__ import annotations

import json
import os
from pathlib import Path

SCHEMA = Path(__file__).resolve().parents[2] / "db" / "schema.sql"


def persist(report: dict, dsn: str | None = None) -> int | None:
    dsn = dsn or os.environ.get("DATABASE_URL")
    if not dsn:
        return None
    import psycopg  # imported lazily: optional dependency
    with psycopg.connect(dsn) as conn, conn.cursor() as cur:
        cur.execute(SCHEMA.read_text(encoding="utf-8"))
        cur.execute("INSERT INTO runs(seed, mode, kpi, report) VALUES (%s,%s,%s,%s) RETURNING id",
                    (report["seed"], report["kpi"]["mode"], json.dumps(report["kpi"]), json.dumps(report)))
        run_id = cur.fetchone()[0]
        for i in report["incidents"]:
            a = i.get("alert") or {}
            cur.execute("""INSERT INTO incidents(run_id,scenario,domain,title,instance,severity,detect_t,lead_time_min,resolved,mttr_auto_min,payload)
                           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
                        (run_id, i["id"], i["domain"], i["title"], i["instance"], a.get("severity"), i.get("detect_t"),
                         i.get("lead_time_min"), i["resolved"], i.get("mttr_auto_min"),
                         json.dumps({k: v for k, v in i.items() if k not in ("series", "series_after")})))
            inc_id = cur.fetchone()[0]
            act = i.get("action")
            if act:
                cur.execute("INSERT INTO actions(incident_id,playbook,command,status,reason) VALUES (%s,%s,%s,%s,%s)",
                            (inc_id, act["playbook"], act["command"], act["status"], act["reason"]))
    return run_id
