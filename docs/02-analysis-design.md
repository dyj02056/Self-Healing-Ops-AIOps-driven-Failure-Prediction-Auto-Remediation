# 02. 분석·설계

## 아키텍처
`simulator`(9개 시나리오, 1분 간격 480샘플, seed 고정) → `detectors`(스트림 재생으로 최초 알림) → `alerts`(Alertmanager v4 payload) → `rulebook`(실제 EDA 룰북 YAML 파싱) → `remediation`(Guard + Executor) → `rca`(LLM|규칙) → `pipeline`(KPI, JSON) → `dashboard`(Neon|정적 JSON).

## 데이터 모델
- `Scenario(id, domain, instance, series, fail_t, fault_t, recovery_min, meta)`, `heal(action_t)`로 조치 후 지표 생성
- `Alert(alertname, severity, instance, domain, t, labels)`; `Rule(alertname, playbook, extra_vars)`; `ActionResult(status, playbook, command, primitive, reason)`
- Neon: `runs(kpi, report JSONB)` ← `incidents` ← `actions` (`db/schema.sql`)

## 주요 결정
| 결정 | 이유 |
|---|---|
| 룰북 YAML을 엔진이 직접 파싱 | 운영(EDA)과 시뮬레이션의 단일 진실 원천 |
| 조치 기본 dry-run, Executor 인터페이스 | 샌드박스 안전, 실제 실행기 교체 가능 |
| Guard: 허용목록·쿨다운·시간당 상한(인스턴스/전체)·보호 IP·값 정규식 | 자동 조치 폭주·인젝션 방지 |
| LLM은 원인 분석에만 사용, 조치 결정에는 불사용 | 프롬프트 인젝션 영향 차단, 실패 시 규칙 폴백 |
| 대시보드 데이터: Neon 우선, 실패 시 정적 JSON | 계정 없이도 동작 |
| 수동 MTTR 30분은 가정값으로 명시 | 근거 없는 수치 주장 방지 |
