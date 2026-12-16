-- Neon (Postgres) schema for Self-Healing Ops incident history
CREATE TABLE IF NOT EXISTS runs (
  id          BIGSERIAL PRIMARY KEY,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  seed        INT NOT NULL,
  mode        TEXT NOT NULL DEFAULT 'dry-run',
  kpi         JSONB NOT NULL,
  report      JSONB NOT NULL  -- full report incl. series, read by the dashboard
);
CREATE TABLE IF NOT EXISTS incidents (
  id          BIGSERIAL PRIMARY KEY,
  run_id      BIGINT NOT NULL REFERENCES runs(id) ON DELETE CASCADE,
  scenario    TEXT NOT NULL,
  domain      TEXT NOT NULL CHECK (domain IN ('network','server','kubernetes','security','ai')),
  title       TEXT NOT NULL,
  instance    TEXT NOT NULL,
  severity    TEXT,
  detect_t    INT,
  lead_time_min INT,
  resolved    BOOLEAN NOT NULL DEFAULT false,
  mttr_auto_min INT,
  payload     JSONB NOT NULL
);
CREATE INDEX IF NOT EXISTS incidents_run_idx ON incidents(run_id);
CREATE INDEX IF NOT EXISTS incidents_domain_idx ON incidents(domain);
CREATE TABLE IF NOT EXISTS actions (
  id          BIGSERIAL PRIMARY KEY,
  incident_id BIGINT NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,
  playbook    TEXT NOT NULL,
  command     TEXT NOT NULL,
  status      TEXT NOT NULL CHECK (status IN ('executed','skipped')),
  reason      TEXT
);
