import type { Incident, Rca } from "./types";

const cache = new Map<string, Rca>(); // per server instance; keeps repeated clicks from spending the key

export class LlmError extends Error {
  constructor(public code: "not_configured" | "bad_url" | "upstream" | "bad_response", msg: string) { super(msg); }
}

/** OpenAI-compatible chat completion (Groq by default). Only reads fields from a stored incident, never free text from the client. */
export async function analyzeWithLlm(
  inc: Incident,
  env: Record<string, string | undefined> = process.env,
  fetchImpl: typeof fetch = fetch,
): Promise<Rca> {
  const key = env.LLM_API_KEY;
  if (!key) throw new LlmError("not_configured", "LLM_API_KEY is not set");
  const base = env.LLM_BASE_URL ?? "https://api.groq.com/openai/v1";
  if (!base.toLowerCase().startsWith("https://")) throw new LlmError("bad_url", "LLM_BASE_URL must use https");
  const model = env.LLM_MODEL ?? "llama-3.3-70b-versatile";
  const ck = `${inc.id}:${model}`;
  const hit = cache.get(ck);
  if (hit) return hit;

  const a = inc.alert;
  const prompt =
    "장애 알림을 보고 원인 분석 초안을 JSON으로만 답하세요. 키: cause(한 줄), summary(2문장), next_steps(문자열 3개 배열).\n" +
    `alertname=${a?.alertname} severity=${a?.severity} domain=${inc.domain} instance=${inc.instance.slice(0, 80)}\n` +
    `summary=${(a?.summary ?? "").slice(0, 200)}`;
  let res: Response;
  try {
    res = await fetchImpl(base.replace(/\/$/, "") + "/chat/completions", {
      method: "POST",
      headers: { "Content-Type": "application/json", Authorization: `Bearer ${key}` },
      body: JSON.stringify({
        model, temperature: 0.2, response_format: { type: "json_object" },
        messages: [{ role: "system", content: "당신은 SRE입니다. 한국어로 간결하게 답합니다." }, { role: "user", content: prompt }],
      }),
      signal: AbortSignal.timeout(15_000),
    });
  } catch (e) {
    throw new LlmError("upstream", e instanceof Error ? e.name : "fetch failed");
  }
  if (!res.ok) throw new LlmError("upstream", `HTTP ${res.status}`);
  try {
    const content = (await res.json()).choices[0].message.content as string;
    const d = JSON.parse(content);
    const rca: Rca = {
      source: "llm", model, cause: String(d.cause), summary: String(d.summary),
      next_steps: (d.next_steps as unknown[]).map(String).slice(0, 5),
    };
    cache.set(ck, rca);
    return rca;
  } catch {
    throw new LlmError("bad_response", "unexpected LLM response");
  }
}
