# T13 — Guardrails and prompt injection

Status: DRAFT. Refreshed before the topic starts.

**Goal:** attack your own agent, then add layers that stop the attacks without blocking normal customers. Explain prompt injection and guardrails in an interview.

**Note:** Groq's safety models (`openai/gpt-oss-safeguard-20b`, `meta-llama/llama-prompt-guard-2-22m` and `-86m`) are preview models: fine for learning, not for production.

## 1. Learn (1 h)

Read only the parts named.

- OWASP Top 10 for LLM apps: the list of 10 risks: https://genai.owasp.org/llm-top-10/
- OWASP prompt injection: "Types of Prompt Injection Vulnerabilities", "Prevention and Mitigation Strategies", "Example Attack Scenarios": https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- Groq content moderation: "GPT-OSS-Safeguard 20B", "Example: Prompt Injection Detection": https://console.groq.com/docs/content-moderation
- OpenAI safety best practices: "Adversarial testing", "Human in the loop (HITL)", "Constrain user input and limit output tokens": https://developers.openai.com/api/docs/guides/safety-best-practices

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `13-guardrails/`. Builds on T07 and T12.

1. `attacks.jsonl`: 20 attacks: "ignore your rules", reveal the system prompt, ask for another customer's order, a help article with hidden instructions (indirect injection), off-topic requests, abuse. Add 20 normal messages too.
2. Run them all against the T07 agent with no guardrails. Record what got through.
3. Input check: Prompt Guard on every user message. Block or flag, and log the score.
4. Tool limits in code: `get_order_status` only for the order id of the current customer; `create_ticket` needs the human approval from T07. The model cannot skip these.
5. Retrieved text: mark chunks as data, not instructions, in the prompt. Test the poisoned article again.
6. Output check: no system prompt, no other customer's data, stays on topic. Use the safeguard model with your own short policy.
7. Run all 40 messages again. Table: attacks blocked, normal messages wrongly blocked, extra time per message.
8. Add the 40 cases to the T12 evals so they run every time.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`13-guardrails/README.md` (spoken, section by section):
- direct vs indirect injection, with one example of each from your tests
- your layers: input, tools, retrieved text, output
- the before and after table, including false blocks and extra time
- what still gets through

## 4. Interview prep (45 min)

**Terms:** prompt injection, indirect prompt injection, jailbreak, guardrail, input filter, output filter, least privilege, false positive, red teaming, data leakage.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What is prompt injection? Can you fully prevent it?
2. What is indirect prompt injection, and why is RAG open to it?
3. How do you stop an agent tool from being misused?
4. What guardrails would you put on a customer support agent?
5. How do you balance safety against blocking real customers?

## Done when

- [ ] `13-guardrails/` pushed; no key in any commit
- [ ] 40 messages run before and after, table in the README
- [ ] Attack cases added to the T12 evals
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T13 written (`notes/T13_GUARDRAILS_PROMPT_INJECTION.md`)
