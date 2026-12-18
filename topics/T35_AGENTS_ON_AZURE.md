# T35 — Agents on Azure

Status: DRAFT. Refreshed before the topic starts.

**Goal:** build the support agent with Microsoft Foundry Agent Service and the Responses API, and compare it with LangGraph (T07) and AWS (T25). Explain agents on Azure in an interview.

**Hands-on only if T33's open check allowed it.**

## 1. Learn (1.5 h)

Read only the parts named.

- Foundry Agent Service: "Agent Service at a glance", "Agent types", "Compare agent types", "Tools and toolboxes", "Use the Responses API for ephemeral agents": https://learn.microsoft.com/en-us/azure/ai-foundry/agents/overview
- Azure OpenAI Responses API: "Generate a text response", "Chaining responses together", "Streaming", "Function calling": https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/responses

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `35-azure-agents/`.

1. A prompt agent in Foundry with the support system prompt.
2. Tools: `get_order_status` and `create_ticket` as functions your code runs (as in T06); `search_help` using the T34 index.
3. Run the 5 T07 scenarios. Note where the human handover fits.
4. The same flow with the Responses API and function calling directly, without the Agent Service. Compare code size and control.
5. Table: LangGraph (T07) vs AWS (T25) vs Foundry Agent Service: state, tools, human handover, tracing, cost, lock-in.
6. Delete the resources.

If not hands-on: write the agent setup and the comparison table from the docs.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`35-azure-agents/README.md` (spoken, section by section):
- the agent on Azure, step by step
- Agent Service vs Responses API alone
- the three-way comparison table
- what you would pick for a client on Azure

## 4. Interview prep (45 min)

**Terms:** Foundry Agent Service, prompt agent, hosted agent, Responses API, function calling, tool, thread.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How would you build an AI agent on Azure?
2. Managed agent service or your own framework: how do you choose?
3. How do you avoid being locked into one cloud's agent service?
4. Compare building agents on AWS and Azure.

## 5. Exam practice (45 min)

Domain "Implement generative AI and agentic solutions": Microsoft Learn practice questions. Note every wrong answer and why.

## Done when

- [ ] `35-azure-agents/` pushed; no key or subscription id in any commit
- [ ] Comparison table in the README
- [ ] Resources deleted (if created)
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] Notes for T35 written (`notes/T35_AGENTS_ON_AZURE.md`)
