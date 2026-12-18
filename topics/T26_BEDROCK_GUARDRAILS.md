# T26 — Bedrock Guardrails

Status: DRAFT. Refreshed before the topic starts.

**Goal:** protect the Bedrock version of the agent with Bedrock Guardrails, and compare them with your own T13 guardrails. Explain managed guardrails in an interview.

## 1. Learn (1 h)

Read only the parts named.

- Bedrock Guardrails: "Content filters", "Denied topics", "Word filters", "Sensitive information filters", "Contextual grounding checks", "Automated Reasoning checks": https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html
- Guardrails in Chat Completions: "Include a guardrail in a chat completion": https://docs.aws.amazon.com/bedrock/latest/userguide/inference-chat-completions.html
- Bedrock pricing: "Guardrails": https://aws.amazon.com/bedrock/pricing/

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `26-bedrock-guardrails/`.

1. A guardrail: prompt attack filter, denied topics (off-topic requests), PII masking (card numbers, phone numbers), contextual grounding on RAG answers.
2. Use it on model calls (Converse or Chat Completions) and on its own (`ApplyGuardrail`) for the input check.
3. Run the 40 T13 messages through it. Table: blocked attacks, wrong blocks, extra time, cost.
4. Compare with your T13 layers. Which catches more? What does only one of them catch?
5. Keep your code-level tool limits (T13 step 4). Write why a guardrail cannot replace them.
6. Add the guardrail runs to the T12 evals.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`26-bedrock-guardrails/README.md` (spoken, section by section):
- the guardrail you built, filter by filter
- Bedrock vs your own: the table
- what guardrails cannot do
- cost and time added per message

## 4. Interview prep (45 min)

**Terms:** Bedrock Guardrails, content filter, denied topic, PII redaction, contextual grounding check, ApplyGuardrail, Automated Reasoning check.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What can Bedrock Guardrails do, and what can they not?
2. How do you stop personal data from reaching the model or the logs?
3. How do you check that a RAG answer is grounded in the sources?
4. Managed guardrails or your own code: how do you decide?

## 5. Exam practice (45 min)

Domain 3 (safety, security, governance): guardrail, PII and responsible AI questions. Note every wrong answer and why.

## Done when

- [ ] `26-bedrock-guardrails/` pushed; no key or account id in any commit
- [ ] Comparison table in the README
- [ ] Guardrail deleted if it has a standing cost; budget checked
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] Notes for T26 written (`notes/T26_BEDROCK_GUARDRAILS.md`)
