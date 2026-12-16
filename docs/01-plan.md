# 01. 구현 계획

승인 기록: ③ 설계 승인 완료 (2026-12-16, 사용자 "승인, 진행"). 실행 방식: 단일 에이전트 인라인 TDD (서브에이전트 미사용 — 이유는 03 로그 참조).

| # | 태스크 | 산출물 |
|---|---|---|
| T1 | 스모크: engine 패키지 + pytest 1회 통과 | engine/pyproject.toml, tests |
| T2 | 시뮬레이터 9개 시나리오 (결정적 seed) | simulator.py |
| T3 | 탐지기 (predict_linear, 룰, IsolationForest) | detectors.py |
| T4 | 알림(Alertmanager payload) + EDA 룰북 파서 | alerts.py, rulebook.py |
| T5 | 조치 실행기(dry-run) + 가드(allowlist/쿨다운/보호 IP) | remediation.py |
| T6 | RCA (LLM OpenAI 호환 + 규칙 폴백) | rca.py |
| T7 | 파이프라인 + CLI + JSON/MD 리포트 | pipeline.py, cli.py |
| T8 | 실제 설정 파일 (Prometheus, Alertmanager, EDA, playbooks, Falco, nft, Wazuh, FRR) + 검증 테스트 | configs/ |
| T9 | Neon 스키마 + 시드/적재 스크립트 | db/ |
| T10 | Next.js 대시보드 (KPI, 차트, 타임라인, 흐름도) + vitest | dashboard/ |
| T11 | README 도식(SVG), 아이콘, 스택 표 | docs/assets, README.md |
| T12 | E2E, 배포(Vercel), 문서 마무리 | docs/* |

리스크: LLM 키 없음(폴백), Vercel 배포 도구 제약, 실서버 검증 불가.
