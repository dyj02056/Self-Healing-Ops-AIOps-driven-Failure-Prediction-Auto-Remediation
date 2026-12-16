# 01. PRD / 설계 (③ 승인 대상)

## 문제와 목적
운영 장애는 징후 → 장애 → 수동 대응 순으로 흘러 MTTR이 길다. 징후 단계에서 예측하고 자동 조치하는 파이프라인과 그 결과를 한눈에 보여 주는 대시보드를 만든다. (와치텍 와치올의 AIOps·자율운영 방향)

## 핵심 기능
| 분야 | 감지 | 자동 조치 |
|---|---|---|
| 네트워크 | 링크 플랩 횟수, 지연 증가 | 인터페이스 재설정 / 경로(OSPF cost) 전환 |
| 서버 | 디스크 `predict_linear` 고갈 예측, 서비스 down | 정리 playbook, 서비스 재시작 |
| K8s | OOMKilled, CrashLoopBackOff | 알림 + Argo CD 롤백 |
| 보안 | SSH 무차별 대입, 컨테이너 이상(Falco) | nftables 공격 IP 차단, 파드 격리 |
| AI | Isolation Forest 이상 탐지, LLM 원인 분석 초안 | 리포트에 RCA 첨부 |

## 흐름
Prometheus/Loki/Wazuh → Alertmanager webhook → Event-Driven Ansible(룰북) → 조치 실행 → 결과 리포트
구현: `simulator → detectors → Alertmanager 형식 알림 → rulebook 매칭 → remediation executor(dry-run) → report(JSON/MD) → RCA(LLM|규칙)`

## 구조
- `engine/selfheal/` simulator, detectors(linear.py, rules.py, iforest.py), alerts.py, rulebook.py, remediation.py, rca.py, pipeline.py, cli.py
- `configs/` 실제 사용 가능한 Prometheus 규칙, Alertmanager, EDA rulebook, Ansible playbook, Falco 규칙, nftables, Wazuh AR, FRR 예시
- `db/schema.sql` Neon 스키마(incidents, alerts, actions)
- `dashboard/` Next.js: 요약 KPI, 분야별 장애→조치 타임라인, 디스크 예측 차트, 이상 점수 차트, 조치 결과 표, RCA 카드, 흐름 도식. 데이터: Neon(있으면) 또는 `data/simulation.json`
- `docs/assets/` README용 SVG(로고, 아키텍처, 흐름, 분야별 카드)

## 성공 기준
1. 시뮬레이션 시나리오 4분야에서 장애 발생 전 탐지, 올바른 조치 선택, 조치 후 지표 회복을 엔진 테스트로 증명
2. 엔진 커버리지 ≥ 80%, 대시보드 빌드·E2E 통과
3. README 최상단 아이콘, 스택 표, 도식 중심 설명. 대시보드가 Vercel에 배포
4. 모든 조치는 dry-run 기본, 허용 목록(allowlist)과 쿨다운·최대 횟수 가드로 폭주 방지

## 범위 밖
실서버 Prometheus/Wazuh 기동, 실제 장비 명령 실행, 인증/멀티테넌시, 결제.

## 접근안과 선택
1. (선택) Python 엔진 + Next.js 대시보드: 실제 설정 파일과 같은 로직을 코드로 검증, scikit-learn 사용 가능
2. TypeScript 단일: 언어 1개지만 scikit-learn 불가
3. Python만 + 정적 HTML: 단순하나 Vercel·Neon 요건과 시각화 품질 부족

## 위험
- LLM 키 부재: 규칙 기반 폴백으로 대응
- 실서버 미검증: 설정 파일은 YAML/문법 검증만, 실동작은 "검증 불가"로 문서화
