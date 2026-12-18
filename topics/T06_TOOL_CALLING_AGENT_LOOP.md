# T06 — Tool calling and the agent loop (plain Python)

Status: DRAFT. Refreshed before the topic starts.

**Goal:** let the LLM call your own Python functions, and write the agent loop by hand with no framework. Explain tool calling and what an agent is in an interview.

## 1. Learn (1 h)

Read only the parts named.

- Groq tool use: "How Tool Use Works", "Supported Models", "Local Tool Calling (Function Calling)", "Parallel Tool Use": https://console.groq.com/docs/tool-use
- Groq local tool calling: "The Three Components of Local Tool Calling", "Complete Multi-Tool Example with Agentic Loop": https://console.groq.com/docs/tool-use/local-tool-calling
- OpenAI function calling (same format): "How it works", "Defining functions", "Handling function calls": https://developers.openai.com/api/docs/guides/function-calling
- Anthropic, building effective agents: "What are agents?", "When (and when not) to use agents", "Building blocks, workflows, and agents": https://www.anthropic.com/engineering/building-effective-agents

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `06-agent-loop/`. Groq only (check the model supports tool use).

1. `tools.py`: three plain functions with fake data: `get_order_status(order_id)`, `search_help(question)` (calls the T05 search), `create_ticket(summary, urgency)`.
2. `schemas.py`: the JSON schema for each tool. Build them from Pydantic models, as in T02.
3. `one_call.py`: one request with the tools. Print the tool call the model asks for. Run the function and send the result back.
4. `agent.py`: the loop. Call the model → run any tool calls → add results to the messages → repeat until the model answers in text. Stop after 5 steps.
5. Safety in code: check tool arguments with Pydantic; unknown tool or bad arguments go back to the model as an error message.
6. `scenarios.py`: 5 chats (order status, help question, both in one message, angry customer → ticket, a request no tool can do). Print every step.
7. `test_tools.py`: pytest for the tools and the argument checks (no API call).

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`06-agent-loop/README.md` (spoken, section by section):
- what a tool call is: the model asks, your code runs it
- the loop, step by step, with one printed run
- why there is a step limit and argument checks
- workflow vs agent: which parts of this app need an agent

## 4. Interview prep (45 min)

**Terms:** tool calling, function calling, tool schema, agent, agent loop, parallel tool calls, step limit, workflow.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What is an AI agent? How is it different from a chatbot?
2. How does tool calling work? Who runs the function?
3. How do you stop an agent from looping forever or calling the wrong tool?
4. When would you use a fixed workflow instead of an agent?
5. Why build the loop by hand before using a framework?

## Done when

- [ ] `06-agent-loop/` pushed; no key in any commit
- [ ] All 5 scenarios run, with each step printed
- [ ] Folder README written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T06 written (`notes/T06_TOOL_CALLING_AGENT_LOOP.md`)
