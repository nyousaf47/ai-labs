# T25 — Agents on AWS: Bedrock models + AgentCore

Status: DRAFT. Refreshed before the topic starts.

**Goal:** know how AWS runs agents today, and run your support agent's logic with Bedrock models. Explain AWS agent options in an interview.

**Open check before this topic (no card, no Paid plan):**
- Bedrock Agents is now "Agents Classic": closed to new sign-ups and in maintenance mode. AWS points new agents to AgentCore with the Strands Agents SDK.
- AgentCore is "Paid plan exclusive" on the Free Tier page, so it is not allowed under the $0 rule.
- Plan: learn AgentCore from the docs only, and build the agent locally with your T07 LangGraph code (and the Strands Agents SDK if it runs locally) on Bedrock models. Add the Strands docs link at refresh.

## 1. Learn (1.5 h)

Read only the parts named.

- Bedrock Agents (Agents Classic notice): https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html
- AgentCore: "What is Amazon Bedrock AgentCore?", "Core services in Amazon Bedrock AgentCore", "Pricing for Amazon Bedrock AgentCore": https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/what-is-bedrock-agentcore.html
- Free Tier: check which plan AgentCore is on: https://aws.amazon.com/free/

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `25-agents-aws/`.

1. The T07 graph with the Bedrock model from T23. Same 5 scenarios; all must pass.
2. Swap `search_help` to use the T24 Knowledge Base `Retrieve` call.
3. Tool permissions: the agent's role can call only its own tools and models. Write the IAM policy.
4. If allowed at refresh: the same agent in the Strands Agents SDK, locally. Compare code size and features with LangGraph.
5. Map your agent to AgentCore services (Runtime, Memory, Gateway, Identity, Observability): which part of your code each would replace. Table in the README.
6. Run the T12 agent evals on the Bedrock version.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`25-agents-aws/README.md` (spoken, section by section):
- AWS agent options today: Agents Classic, AgentCore, your own code
- your agent on Bedrock: what changed and what did not
- the AgentCore mapping table
- what you would choose for a client, and why

## 4. Interview prep (45 min)

**Terms:** Bedrock Agents (Agents Classic), AgentCore, Runtime, Memory, Gateway, action group, agent framework, Strands Agents SDK.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How would you build and run an AI agent on AWS today?
2. What does AgentCore give you that your own code does not?
3. How do you give an agent safe access to company systems on AWS?
4. Framework or managed service for agents: how do you choose?

Say "I have not used AgentCore hands-on" if that is true.

## 5. Exam practice (45 min)

Domain 2: agent and integration questions. Note every wrong answer and why.

## Done when

- [ ] `25-agents-aws/` pushed; no key or account id in any commit
- [ ] Agent passes the 5 scenarios on Bedrock; AgentCore mapping table written
- [ ] Budget checked
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] Notes for T25 written (`notes/T25_AGENTS_ON_AWS.md`)
