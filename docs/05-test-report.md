# 05. 테스트 리포트 (2026-12-16)

| 명령 | 결과 |
|---|---|
| `cd engine && python -m pytest --cov=selfheal` | **51 passed**, 커버리지 **96%** (미커버: `__main__.py`, db.py의 psycopg 경로 등) |
| `cd dashboard && npx vitest run` | 3 passed (정적 폴백, DB 불가 시 폴백, 형상 검증) |
| `npx tsc --noEmit` / `npx next build` | 오류 없음 |
| `CHROMIUM_PATH=/opt/pw-browsers/chromium npx playwright test` | 4 passed (KPI·흐름·도메인, 사건 선택→차트·명령·RCA, API, 모바일 가로 스크롤 없음) |
| Vercel 배포 후 `GET /api/incidents` | 200, 9건, `source: static` |

엔진 테스트가 증명하는 것: 4분야 장애 탐지(예측형은 장애 전, 디스크 244분 전), 룰북→playbook 매칭, 조치 후 지표 회복, Guard(보호 IP·쿨다운·상한·값 검증·allowlist), RCA 폴백, Isolation Forest 무오탐.

실패와 수정: 검토 후 Guard 강화 과정에서 시뮬레이션 IP·인스턴스 이름이 새 검증에 걸려 2건 실패 → 시뮬레이션 데이터 수정 후 전부 통과.

## 검증 불가 항목 (사용자가 확인하는 방법)
| 항목 | 이유 | 확인 방법 |
|---|---|---|
| Prometheus 규칙·Alertmanager·EDA 실제 동작 | 서버 미기동 | `promtool check rules configs/prometheus/rules.yml`, `ansible-rulebook --rulebook configs/eda/rulebook.yml -i inventory` |
| Ansible playbook 실행 | 대상 장비 없음 | `ansible-playbook --syntax-check`, `--check` 모드 |
| Falco/Wazuh/nftables 규칙 | 미설치 | 각 도구의 설정 검증 명령으로 로드 |
| Neon 실연동 | 연결 도구·DB 없음 | `DATABASE_URL` 설정 후 README의 persist 명령 실행, 대시보드 배지가 "Neon Postgres"로 바뀌는지 확인 |
| LLM(Groq) 호출 | 샌드박스에서 해당 호스트 불가 | `LLM_API_KEY` 설정 후 RCA 배지가 `LLM <모델>`로 표시되는지 확인 (mock 응답 파싱은 테스트됨) |
