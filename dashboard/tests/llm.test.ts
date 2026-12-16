import { describe, expect, it, vi } from "vitest";
import { analyzeWithLlm, LlmError } from "../lib/llm";
import type { Incident } from "../lib/types";

const inc = { id: "t1", domain: "server", title: "x", instance: "h:/v", alert: { alertname: "A", severity: "warning", summary: "s", t: 1 } } as unknown as Incident;
const ok = (body: unknown) => vi.fn(async () => new Response(JSON.stringify({ choices: [{ message: { content: JSON.stringify(body) } }] }), { status: 200 }));

describe("analyzeWithLlm", () => {
  it("requires a key", async () => {
    await expect(analyzeWithLlm(inc, {})).rejects.toMatchObject({ code: "not_configured" });
  });
  it("rejects non-https base url", async () => {
    await expect(analyzeWithLlm(inc, { LLM_API_KEY: "k", LLM_BASE_URL: "http://x" })).rejects.toMatchObject({ code: "bad_url" });
  });
  it("parses an OpenAI-style response and caches it", async () => {
    const f = ok({ cause: "c", summary: "s", next_steps: ["a", "b"] });
    const env = { LLM_API_KEY: "k", LLM_MODEL: "m1" };
    const r = await analyzeWithLlm(inc, env, f as unknown as typeof fetch);
    expect(r).toMatchObject({ source: "llm", model: "m1", cause: "c" });
    await analyzeWithLlm(inc, env, f as unknown as typeof fetch);
    expect(f).toHaveBeenCalledTimes(1);
  });
  it("maps upstream errors", async () => {
    const f = vi.fn(async () => new Response("no", { status: 429 }));
    await expect(analyzeWithLlm({ ...inc, id: "t2" }, { LLM_API_KEY: "k" }, f as unknown as typeof fetch)).rejects.toBeInstanceOf(LlmError);
  });
  it("rejects malformed content", async () => {
    const f = vi.fn(async () => new Response(JSON.stringify({ choices: [{ message: { content: "not json" } }] })));
    await expect(analyzeWithLlm({ ...inc, id: "t3" }, { LLM_API_KEY: "k" }, f as unknown as typeof fetch)).rejects.toMatchObject({ code: "bad_response" });
  });
});
