# T31 — AI security (OWASP LLM Top 10)

Status: DRAFT. Refreshed before the topic starts.

**Goal:** review the whole support agent against the OWASP Top 10 for LLM applications (2026), fix what you find, and explain AI security risks in an interview.

## 1. Learn (1.5 h)

Read only the parts named.

- OWASP Top 10 for LLM Applications 2026: all 10 risks (LLM01 Prompt Injection … LLM10 Improper Output Handling): https://genai.owasp.org/top-10-for-llm-applications-2026/
- NIST AI Risk Management Framework: "Overview of the AI RMF": https://www.nist.gov/itl/ai-risk-management-framework
- gitleaks: "Installing", "Pre-Commit", "Usage" (note: feature complete, security fixes only): https://github.com/gitleaks/gitleaks

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `31-ai-security/`.

1. Threat model: draw the app (user, API, LLM, RAG, tools, database, logs) and mark where data crosses a trust boundary.
2. Go through all 10 OWASP risks. For each: does it apply, where, what protects it today (T13, T26, IAM), what is missing.
3. Fix the top 3 gaps. Examples: excessive agency (tools do more than needed), sensitive data in logs, unbounded consumption (no token or request limits), improper output handling (model output shown as HTML).
4. Supply chain: pin dependency versions; list where each model and package comes from.
5. Secrets: add gitleaks as a pre-commit hook; scan the whole repo history.
6. Add a test for each fix to the T12 evals.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`31-ai-security/README.md` (spoken, section by section):
- the threat model picture
- the OWASP table: risk, where, protection, gap
- the 3 fixes and their tests
- what is still open

## 4. Interview prep (45 min)

**Terms:** threat model, trust boundary, OWASP LLM Top 10, excessive agency, sensitive information disclosure, unbounded consumption, supply chain, data poisoning, secret scanning, AI RMF.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What are the main security risks of an LLM app?
2. What is excessive agency, and how do you limit it?
3. How do you stop sensitive data leaking through an AI app?
4. How would you run a security review of a client's AI agent?
5. What is data poisoning, and how could it hit a RAG system?

## Done when

- [ ] `31-ai-security/` pushed; no key in any commit; gitleaks scan clean
- [ ] OWASP table and threat model in the README; 3 fixes with tests
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T31 written (`notes/T31_AI_SECURITY_OWASP.md`)
