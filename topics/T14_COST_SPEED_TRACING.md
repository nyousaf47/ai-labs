# T14 — Cost, speed and tracing

Status: DRAFT. Refreshed before the topic starts.

**Goal:** see every LLM call, its tokens, time and cost, and make the agent cheaper and faster with numbers to show for it. Explain cost and latency trade-offs in an interview.

**Check at refresh:** self-hosted Langfuse runs 7 services in Docker and asks for 16 GiB RAM. Check the Mac can run it next to the app. Groq prices: take them from the Groq console; the pricing page did not show them when checked.

## 1. Learn (1 h)

Read only the parts named.

- Langfuse with Docker Compose: "Requirements", "Get Started", "Shutdown": https://langfuse.com/self-hosting/docker-compose
- Langfuse first trace: "Manual installation": https://langfuse.com/docs/observability/get-started
- Langfuse OpenAI SDK: "How it works", "OpenAI token usage on streamed responses": https://langfuse.com/integrations/model-providers/openai-py
- Langfuse LangGraph: "Getting Started": https://langfuse.com/integrations/frameworks/langchain
- Langfuse cost tracking: "How cost tracking works", "Adding custom model definitions": https://langfuse.com/docs/observability/features/token-and-cost-tracking
- Groq prompt caching: "How It Works", "Supported Models", "Pricing", "Structuring Prompts for Optimal Caching": https://console.groq.com/docs/prompt-caching
- Groq rate limits: "Rate Limit Headers", "Handling Rate Limits": https://console.groq.com/docs/rate-limits
- LiveKit observability (then the "Data hooks" page it links, for voice metrics): https://docs.livekit.io/agents/build/metrics/

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `14-cost-tracing/`. Builds on T07, T09 and T12.

1. Start Langfuse locally. Keep its keys in `.env`.
2. Trace the T05 `/ask` flow and the T07 graph. Open one trace and name every step in it.
3. Add a custom model definition with the Groq prices, so Langfuse shows cost per call.
4. Baseline: run the T12 test set. Record cost per question, tokens, and p50 / p95 time.
5. Make it cheaper: shorter prompt, fewer chunks, a smaller model for triage, prompt caching (static part of the prompt first). Change one thing at a time. Run the evals after each and keep only changes that do not drop the scores.
6. Rate limits: read the Groq rate-limit headers; on a 429, wait for `retry-after` and retry, with a limit.
7. Voice: log the LiveKit metrics (time to first token, time to first audio byte, end-of-turn delay) for 10 turns.
8. Cost sheet: cost per conversation and per month for 1,000 conversations, with your numbers.
9. Stop Langfuse when done (`docker compose down`).

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`14-cost-tracing/README.md` (spoken, section by section):
- what a trace shows, with one screenshot
- before and after: cost, speed and eval scores for each change
- the voice latency numbers and where the time goes
- your cost sheet for 1,000 conversations

## 4. Interview prep (45 min)

**Terms:** tracing, span, observability, p50, p95, prompt caching, rate limit, 429, retry with backoff, model routing, cost per conversation.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How do you track cost and speed of an LLM app in production?
2. How do you cut LLM cost without making answers worse?
3. What is prompt caching, and how do you write prompts to use it?
4. How do you handle rate limits from an LLM provider?
5. A client asks what the bot will cost per month. How do you work it out?

## Done when

- [ ] `14-cost-tracing/` pushed; no key in any commit
- [ ] Before and after table with cost, speed and eval scores in the README
- [ ] Cost sheet for 1,000 conversations written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T14 written (`notes/T14_COST_SPEED_TRACING.md`)
