<p align="center">
  <img src="docs/assets/logo.svg" width="120" alt="Self-Healing Ops 로고">
</p>

<h1 align="center">Self-Healing Ops</h1>
<p align="center"><b>AIOps 기반 장애 예측 · 자동 복구</b><br>징후를 먼저 감지하고, 사람 없이 조치하고, 결과를 리포트합니다.</p>

---

## 🧰 기술 스택 · 오픈소스

| 구분 | 기술 | 쓰임 | 이 저장소에서 |
|---|---|---|---|
| 🐍 엔진 | Python 3.13 · numpy · PyYAML | 시뮬레이터, 탐지, 룰 엔진, 조치 | 코드 구현 |
| 🤖 AI | scikit-learn (Isolation Forest) | 다변량 이상 탐지 | 코드 구현 |
| 🧠 LLM | Groq (OpenAI 호환) / Cerebras · Gemini · OpenRouter 교체 가능 | 원인 분석 초안 | 코드 구현 (키 없으면 규칙 기반) |
| 🖥️ 대시보드 | Next.js 16 · React 19 · TypeScript · 자체 SVG 차트 · lucide-react | 결과 시각화 | 코드 구현 |
| 🗄️ DB | Neon (Postgres) · `@neondatabase/serverless` | 사건 이력 저장 | 스키마 + 연동 (없으면 정적 데이터) |
| 🚀 배포 | Vercel | 대시보드 호스팅 | `dashboard/` |
| 🧪 테스트 | pytest · vitest · Playwright | 엔진 / 데이터 로더 / E2E | 실행 가능 |
| 📈 Prometheus | 지표 수집, `predict_linear` | 디스크 고갈 예측 규칙 | `configs/prometheus/` |
| 🔔 Alertmanager | 알림 라우팅 webhook | EDA로 전달 | `configs/alertmanager/` |
| ⚙️ Event-Driven Ansible | 룰북 기반 이벤트 처리 | 알림 → playbook 매칭 | `configs/eda/` (엔진이 같은 파일을 읽음) |
| 📜 Ansible | 조치 playbook 8종 | 정리·재시작·롤백·차단 | `configs/playbooks/` |
| 🌐 FRRouting | OSPF 경로 비용 변경 | 지연 시 경로 전환 | `configs/frr/` |
| ☸️ Argo CD · kube-state-metrics | 롤백, OOM/CrashLoop 지표 | 쿠버네티스 복구 | playbook + 규칙 |
| 🛡️ Wazuh Active Response | SSH 무차별 대입 차단 | 공격 IP 차단 | `configs/wazuh/` |
| 👁️ Falco | 컨테이너 이상 행위 탐지 | 파드 격리 | `configs/falco/` |
| 🧱 nftables | 차단 목록(set) | IP 드롭 | `configs/nftables/` |

> Loki는 로그 소스로 흐름도에 포함되며, 이 저장소에서는 로그형 이벤트(SSH 실패, Falco)를 시뮬레이터가 대신 생성합니다.

> 🌐 **배포**: Vercel `self-healing-ops` (Vercel Authentication 보호 중 — 로그인한 계정으로 접근) · 📚 단계별 문서: [`docs/`](docs)

## 🗺️ 한눈에 보기

![흐름](docs/assets/architecture.svg)

![분야별](docs/assets/domains.svg)

| 분야 | 감지 | 자동 조치 | 엔진 탐지 방식 |
|---|---|---|---|
| 🌐 네트워크 | 링크 플랩 · 지연 증가 | 인터페이스 재설정 / 경로 전환 | 5분 변경 횟수, `predict_linear` |
| 🖥️ 서버 | 디스크 고갈 예측 · 서비스 다운 | 정리 playbook / 재시작 | `predict_linear`(4시간), up=0 2분 |
| ☸️ 쿠버네티스 | OOMKilled · CrashLoop | 알림 + 롤백 | 종료 사유 · 대기 사유 |
| 🛡️ 보안 | SSH 무차별 대입 · 컨테이너 이상 | IP 차단 / 파드 격리 | 분당 실패 ≥20, Falco 경보 |
| 🤖 AI | 다변량 이상 | LLM 원인 분석 + 스케일 아웃 | Isolation Forest |

## 📊 결과 (시뮬레이션, seed 42)

| 지표 | 값 |
|---|---|
| 자동 복구 | **9 / 9** |
| 장애 전 예측 탐지 | **4건** (디스크 · 링크 플랩 · 지연 · 이상 탐지) |
| 평균 예측 선행 시간 | **93분** |
| 평균 자동 복구 시간 | **2.6분** (수동 30분은 비교용 **가정값**) |

![복구 시간](docs/assets/mttr.svg)

### 대시보드

![대시보드](docs/assets/dashboard.png)

## 🚀 실행 방법

```bash
# 1) 엔진: 시뮬레이션 실행 → 대시보드용 JSON + 마크다운 리포트
cd engine
pip install -e ".[dev]"
python -m selfheal run --out ../dashboard/public/data/simulation.json --md ../docs/simulation-report.md
python -m pytest --cov=selfheal            # 51개 테스트, 커버리지 96%

# 2) 대시보드
cd ../dashboard
npm install
npm run dev                                 # http://localhost:3000
npm test                                    # vitest
npx playwright install chromium && npm run e2e   # E2E (사전 설치 Chromium은 CHROMIUM_PATH 지정)
```

### 환경 변수 (모두 선택)

| 변수 | 용도 |
|---|---|
| `DATABASE_URL` | Neon 연결 문자열. 있으면 최신 run을 DB에서 읽고, 없거나 실패하면 정적 JSON 사용 |
| `LLM_API_KEY` · `LLM_BASE_URL` · `LLM_MODEL` | OpenAI 호환 LLM. 기본 Groq(`https://api.groq.com/openai/v1`). 실패하면 규칙 기반 요약 |

Neon에 적재: `pip install "psycopg[binary]"` 후 `DATABASE_URL=... python -c "from selfheal.pipeline import run_all; from selfheal.db import persist; print(persist(run_all()))"` (스키마는 `db/schema.sql`이 자동 생성됩니다).

### 🧠 LLM 선택 가이드 (2026-12 조사)

| 후보 | 장점 | 비고 |
|---|---|---|
| **Groq** (기본) | 매우 빠른 응답, OpenAI 호환, 무료 티어 | 한도가 자주 바뀜 |
| Cerebras | 초고속 추론 | 무료/체험 정책 확인 필요 |
| Gemini Flash | 큰 컨텍스트, 무료 티어 | 속도는 위 둘보다 느린 편 |
| OpenRouter `:free` | 여러 모델을 한 키로 | 일/분당 호출 제한이 엄격 |

무료 한도는 출처마다 수치가 달라 각 공급자 대시보드에서 확인하세요. 프롬프트는 학습에 쓰일 수 있으므로 민감 로그는 보내지 마세요.

## 🛡️ 안전장치

허용목록(룰북에 있고 `configs/`에 실제 존재하는 playbook만) · 쿨다운 15분 · 인스턴스당 시간당 3회 · 사설/루프백 IP 차단 금지 · **기본 dry-run**(명령만 기록)

## 📁 구조

```
engine/selfheal/   simulator · detectors · alerts · rulebook · remediation · rca · pipeline · db · cli
configs/           prometheus · alertmanager · eda · playbooks · falco · nftables · wazuh · frr
dashboard/         Next.js 대시보드 (+ vitest, Playwright)
db/schema.sql      Neon 스키마
docs/              단계별 문서(00~07), 도식, 시뮬레이션 리포트
```

## ⚠️ 한계

- Prometheus·Wazuh·Kubernetes 실서버는 띄우지 않았습니다. 설정 파일은 문법(YAML) 검증까지만 했고 **실환경 동작은 검증하지 못했습니다.**
- 조치는 dry-run입니다. 실제 실행기는 `Executor` 인터페이스로 분리되어 있습니다.
- 수동 대응 30분은 비교용 가정이며 실측이 아닙니다.
