"""Root-cause-analysis draft: OpenAI-compatible LLM (Groq/Cerebras/Gemini/OpenRouter) with rule-based fallback."""
from __future__ import annotations

import json
import os
import urllib.request

from .alerts import Alert

KNOWLEDGE = {
    "DiskWillFillIn4h": ("로그/임시 파일 누적 증가", ["logrotate 설정과 보관 기간 점검", "/var 사용량 상위 디렉터리 확인", "디스크 증설 또는 보관 정책 조정"]),
    "ServiceDown": ("프로세스 크래시 또는 의존성 장애", ["systemd 로그(journalctl -u) 확인", "최근 배포·설정 변경 확인", "헬스체크 알림 임계 재검토"]),
    "LinkFlapping": ("광모듈/케이블 불량 또는 포트 오류", ["인터페이스 에러 카운터(CRC) 확인", "SFP·케이블 교체 검토", "flap dampening 설정"]),
    "LatencyDegrading": ("경로 혼잡 또는 상위 회선 품질 저하", ["트래픽 상위 플로우 확인", "백업 경로 상태 점검", "QoS 정책 검토"]),
    "PodOOMKilled": ("메모리 limit 부족 또는 누수(최근 배포 의심)", ["최근 배포 diff·힙 프로파일 확인", "memory limit/request 재산정", "롤백 후 원인 수정 배포"]),
    "PodCrashLooping": ("기동 실패(설정 오류·의존성 연결 실패)", ["kubectl logs --previous 확인", "ConfigMap/Secret 변경 이력 확인", "readiness/liveness 프로브 점검"]),
    "SSHBruteForce": ("외부 자동화 공격(자격 증명 대입)", ["SSH 키 인증 전용·root 로그인 금지", "fail2ban/Wazuh 차단 정책 유지", "공격 IP 평판 확인"]),
    "FalcoContainerAnomaly": ("컨테이너 내 비정상 셸 실행(침해 가능성)", ["파드 격리 후 포렌식 보존", "이미지·계정 탈취 여부 조사", "읽기 전용 루트 FS 적용"]),
    "AnomalyDetected": ("부하 급증으로 인한 CPU·지연·오류 동시 상승", ["트래픽 출처와 배포 이력 확인", "오토스케일 정책 점검", "다운스트림 의존성 상태 확인"]),
}


def rule_based(alert: Alert) -> dict:
    cause, steps = KNOWLEDGE.get(alert.alertname, ("원인 미상", ["수동 점검 필요"]))
    return {"source": "rule-based", "model": None, "cause": cause,
            "summary": f"{alert.summary}. 가능성 높은 원인: {cause}.", "next_steps": steps}


def _llm(alert: Alert, base_url: str, key: str, model: str, timeout: float = 15) -> dict:
    if not base_url.lower().startswith("https://"):
        raise ValueError("LLM_BASE_URL must use https")
    prompt = (f"장애 알림을 보고 원인 분석 초안을 JSON으로만 답하세요. 키: cause(한 줄), summary(2문장), next_steps(문자열 3개 배열).\n"
              f"alertname={alert.alertname} severity={alert.severity} domain={alert.domain} instance={alert.instance}\n"
              f"summary={alert.summary[:200]} value={alert.value}")
    body = json.dumps({"model": model, "temperature": 0.2, "response_format": {"type": "json_object"},
                       "messages": [{"role": "system", "content": "당신은 SRE입니다. 한국어로 간결하게 답합니다."},
                                    {"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", body,
                                 {"Content-Type": "application/json", "Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 (https base_url from env)
        content = json.load(r)["choices"][0]["message"]["content"]
    data = json.loads(content)
    steps = [str(x) for x in data["next_steps"]][:5]
    return {"source": "llm", "model": model, "cause": str(data["cause"]), "summary": str(data["summary"]), "next_steps": steps}


def analyze(alert: Alert, env: dict | None = None) -> dict:
    """Uses LLM_BASE_URL / LLM_API_KEY / LLM_MODEL when set; any failure falls back to rules."""
    env = os.environ if env is None else env
    key = env.get("LLM_API_KEY")
    if not key:
        return rule_based(alert)
    base = env.get("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    model = env.get("LLM_MODEL", "llama-3.3-70b-versatile")
    try:
        return _llm(alert, base, key, model)
    except Exception as e:  # network, auth, rate limit, bad JSON -> never block remediation
        out = rule_based(alert)
        out["fallback_reason"] = type(e).__name__
        return out
