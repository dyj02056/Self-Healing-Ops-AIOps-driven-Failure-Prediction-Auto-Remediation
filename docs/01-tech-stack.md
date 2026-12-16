# 01. 기술 스택 (조사일 2026-12-16)

| 계층 | 선택 | 근거 | 등급 |
|---|---|---|---|
| 엔진 | Python 3.13, numpy, scikit-learn 1.10 (IsolationForest), PyYAML | 예측·이상탐지·룰 엔진, 단일 언어로 시뮬레이터 포함 | A |
| 테스트(엔진) | pytest 9, pytest-cov | 커버리지 80% 확인 | A |
| 대시보드 | Next.js (App Router) + TypeScript, 자체 SVG 차트, lucide-react 아이콘 | Vercel 최적, 의존성 최소 | A |
| 테스트(대시보드) | vitest, Playwright(사전설치 Chromium) E2E | 데이터 로더 단위 + 화면 E2E | A |
| DB | Neon Postgres (@neondatabase/serverless). `DATABASE_URL` 없으면 정적 시뮬레이션 JSON 폴백 | 허용됨, 계정 없이도 동작 | A |
| 배포 | Vercel (MCP 사용) | 허용됨 | A |
| LLM | **Groq 우선**(OpenAI 호환, LPU 고속, 무료 티어) / 대체: Cerebras(초고속), Gemini Flash(대용량 컨텍스트·무료), OpenRouter(:free 모델 라우팅). 환경변수 `LLM_BASE_URL/LLM_API_KEY/LLM_MODEL`로 교체. 키 없으면 규칙 기반 폴백 | 무료 한도는 자주 바뀌므로 코드에 고정하지 않음 | A |

## 실제 운영용 오픈소스 (설정 파일 제공)
Prometheus, Alertmanager, Loki, Event-Driven Ansible, Ansible, FRRouting, Argo CD, kube-state-metrics, Wazuh Active Response, Falco, nftables.

## 비허용/미사용
- 유료 결제, 외부 OAuth: 미사용. 실서버(Prometheus 등) 기동: 샌드박스 불가 → 시뮬레이터로 대체, 설정 파일은 문법 검증만.
- Neon 프로젝트 생성: 허용됐으나 Neon 연결 도구가 없어 스키마·마이그레이션 스크립트까지만 제공(사용자가 연결 문자열 설정).

## 참고
LLM 무료 한도 비교: https://openrouter.ai/blog/tutorials/free-llm-apis-compared/ (출처 간 수치가 달라 각 공급자 대시보드에서 확인 필요)
