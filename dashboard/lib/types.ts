export type Domain = "network" | "server" | "kubernetes" | "security" | "ai";

export interface Rca { source: string; model: string | null; cause: string; summary: string; next_steps: string[]; fallback_reason?: string }
export interface Action { status: "executed" | "skipped"; playbook: string; command: string; primitive: string; reason: string; t: number }
export interface Incident {
  id: string; domain: Domain; title: string; instance: string; fault_t: number; fail_t: number | null; step: number;
  series: Record<string, number[]>; series_after?: Record<string, number[]>;
  detected: boolean; resolved: boolean;
  alertmanager_payload?: unknown;
  alert?: { alertname: string; severity: string; summary: string; t: number };
  rule?: string | null; action?: Action | null; detect_t?: number; recovered_t?: number | null;
  lead_time_min?: number | null; predictive?: boolean; mttr_auto_min?: number | null; mttr_manual_min?: number;
  prevented_downtime_min?: number; rca?: Rca;
}
export interface Kpi {
  incidents: number; detected: number; auto_resolved: number; predictive: number; avg_lead_time_min: number;
  avg_mttr_auto_min: number; mttr_manual_min: number; prevented_downtime_min: number; mode: string;
}
export interface Report { seed: number; step_min: number; kpi: Kpi; incidents: Incident[]; commands: string[] }
export interface Loaded { report: Report; source: "neon" | "static" }
