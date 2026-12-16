# 00. 접수

- **목표**: 장애 징후(네트워크·서버·K8s·보안)를 미리 감지하고, 사람 개입 없이 자동 조치하며 결과를 리포트하는 Self-Healing Ops(AIOps) 프로젝트를 만든다.
- **제약**: README 최상단 아이콘 + 기술스택/오픈소스 표, 텍스트보다 도식·아이콘 중심, 대시보드 제공, DB는 Neon, 배포는 Vercel.
- **가정**
  1. 샌드박스에서 Prometheus/Wazuh/K8s 실서버는 기동 불가 → 시뮬레이터 + 실제 사용 가능한 설정 파일(Prometheus rules, Alertmanager, EDA rulebook, playbook, Falco, nftables, FRR)을 함께 제공한다.
  2. 조치는 기본 dry-run(명령 로그만 생성)이며 실행기는 인터페이스로 분리한다.
  3. LLM은 OpenAI 호환 API(Groq 기본, Gemini·Cerebras·OpenRouter 교체 가능), 키가 없으면 규칙 기반 요약으로 폴백한다.
- **모드**: 전체 (사용자 선택)
- **허용 서비스**: Vercel 배포, Neon 프로젝트 생성, LLM API, GitHub push(작업 브랜치 claude/tender-bell-sfhsdt)
- **사전 점검**: 필요 스킬 모두 사용 가능, Agent 도구 사용 가능. 대체 사용 없음.
