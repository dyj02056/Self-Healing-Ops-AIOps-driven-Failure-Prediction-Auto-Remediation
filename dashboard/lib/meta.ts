import type { Domain } from "./types";

export const DOMAIN_META: Record<Domain, { label: string; color: string; tools: string[]; flow: [string, string] }> = {
  network: { label: "네트워크", color: "#38bdf8", tools: ["FRRouting", "Ansible"], flow: ["링크 플랩·지연 증가", "인터페이스 재설정 / 경로 전환"] },
  server: { label: "서버", color: "#34d399", tools: ["Prometheus", "Event-Driven Ansible"], flow: ["디스크 고갈 예측·서비스 다운", "정리 playbook / 재시작"] },
  kubernetes: { label: "쿠버네티스", color: "#a78bfa", tools: ["Argo CD", "kube-state-metrics"], flow: ["OOMKilled·CrashLoop", "알림 + 롤백"] },
  security: { label: "보안", color: "#fb7185", tools: ["Wazuh", "Falco", "nftables"], flow: ["SSH 무차별 대입·컨테이너 이상", "공격 IP 차단 / 파드 격리"] },
  ai: { label: "AI", color: "#fbbf24", tools: ["scikit-learn", "LLM(Groq)"], flow: ["Isolation Forest 이상 탐지", "원인 분석 초안 + 스케일 아웃"] },
};

/** Which series to plot per scenario, with unit and the threshold/limit that defines failure. */
export const CHART_META: Record<string, { key: string; label: string; unit: string; limit?: number; limitLabel?: string }> = {
  server_disk: { key: "disk_used_pct", label: "디스크 사용률", unit: "%", limit: 100, limitLabel: "가득 참" },
  server_service_down: { key: "http_5xx_pct", label: "HTTP 5xx 비율", unit: "%" },
  network_link_flap: { key: "if_flaps_5m", label: "5분간 링크 상태 변경", unit: "회", limit: 3, limitLabel: "탐지 임계" },
  network_latency: { key: "latency_ms", label: "지연", unit: "ms", limit: 80, limitLabel: "SLO 80ms" },
  k8s_oomkilled: { key: "mem_ratio", label: "메모리 사용/limit", unit: "", limit: 1, limitLabel: "limit" },
  k8s_crashloop: { key: "restarts", label: "재시작 횟수", unit: "회" },
  security_ssh_bruteforce: { key: "ssh_failed_per_min", label: "SSH 로그인 실패", unit: "/분", limit: 20, limitLabel: "차단 임계" },
  security_container_anomaly: { key: "falco_alerts", label: "Falco 경보", unit: "" },
  ai_anomaly: { key: "latency_ms", label: "지연 (이상 탐지 대상)", unit: "ms" },
};
