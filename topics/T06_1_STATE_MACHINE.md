# T06.1 — State machines: control the agent

Status: DRAFT. Refreshed before the topic starts.

**Goal:** the T06 loop lets the model pick any tool at any time. Here we put it on rails. First a plain state machine with no AI, then a `step` field that decides which tools and prompt the model gets, moved only by our code. We should be able to explain in an interview how to control an agent.

**Key ideas:**
- A state machine is always in exactly one state. It moves only when an event happens that the table allows. Any move not in the table is refused.
- A prompt line is a request. A tool we never send is a rule. The step prompt guides, and the tool filter enforces.
- The step plugs into the loop in 3 places. **A:** before each call, send only this step's tools and prompt. **B:** when a tool call comes back, block it if it is not allowed in this step. **C:** after a tool works, our code moves the step.
- The model never moves the step. Words never move it either: if a decision matters, it must be a tool call.

## 1. Learn (45 min)

Read only the parts named. Part 1 is plain Python, so it needs no library docs.

- Python `enum`: "StrEnum", so a mistyped state name fails at once: https://docs.python.org/3/library/enum.html#enum.StrEnum
- Python `match` statements: https://docs.python.org/3/tutorial/controlflow.html#match-statements
- Groq tool use: the `tools` and `tool_choice` parameters. Both are sent with every call, so they can change between calls: https://console.groq.com/docs/tool-use
- OpenAI function calling: "Tool choice", including allowed tools, which is the same idea built into the API: https://developers.openai.com/api/docs/guides/function-calling#tool-choice
- Anthropic, building effective agents: "Building blocks, workflows, and agents" and "Workflow: Routing": https://www.anthropic.com/engineering/building-effective-agents
- Preview for T07, LangGraph Graph API: "State", "Conditional edges", "Command": https://docs.langchain.com/oss/python/langgraph/graph-api

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `06-1-state-machine/`. Groq only. Builds on the T06 loop: its step limit and errors returned as tool results stay.

**Part 1: a state machine with no AI**

1. `order_flags.py`: an order kept as yes/no flags (`is_paid`, `is_shipped`, `is_cancelled`). Show that a bug can make it cancelled and shipped at once.
2. `order_machine.py`: the same order as one state. Use `TRANSITIONS = {(state, event): next_state}`, `send(state, event)` that refuses moves not in the table, and `allowed_events(state)`. States: `placed`, `paid`, `shipped`, `delivered`, `cancelled`, `refund_due`, `refunded`.
3. `test_order_machine.py`: every allowed move works, a wrong move is refused, final states have no moves out, and every state can be reached.

**Part 2: a state machine that controls the agent**

4. `step_agent.py`: the T06 agent with `state = {"step": "browsing", "messages": [...]}`. The step carries across messages.
   - `ALWAYS_TOOLS`: look tools that only read (`get_order_status`, `search_help`). They are sent in every step.
   - `STEP_TOOLS`, `STEP_PROMPTS`, `MOVES`: action tools only in their own step. `browsing` is the hub. `start_ticket` is a signal tool that only moves the step to `collecting_ticket`. `create_ticket` moves it back to `browsing`. `go_back` returns to the hub from any step, so no step is a dead end.
   - Places A, B and C in the loop. B checks the step the model saw **and** the step we are in now, so two `create_ticket` calls in one reply cannot both run.
   - Details collected so far (order id, summary) are kept in the state, not only in the chat history.
5. `scenarios.py`: 5 chats. A greeting does not move the step. A help question. "My parcel arrived broken" leads to a ticket. A bad order id gives no move, and the agent asks again. "Never mind" uses `go_back`. Print the step and tools each round.
6. `test_step_agent.py`: pytest with a fake model, no API call. A tool not in the step is blocked, a failed tool never moves the step, every step has a prompt and a way back, and a duplicate `create_ticket` is blocked.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`06-1-state-machine/README.md` (spoken, section by section):
- flags vs one state: the before-and-after output
- the step diagram: hub, spokes and every move
- the 3 places (A, B, C), with one printed run
- what the table controls (which moves are possible) and what the model still decides (which allowed move to take)
- where this design is weak: it controls actions, not words; a step lives in memory until T07 adds the checkpointer

## 4. Interview prep (45 min)

**Terms:** state machine, state, event, transition, final state, transition table, step, hub, look tool, action tool, signal tool, guide vs enforce.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How do you stop an agent from taking an action too early, such as a refund before the order is checked?
2. Why is hiding a tool stronger than a prompt line that says "do not use it yet"?
3. Who moves the step, the model or your code? When exactly?
4. Is a step-controlled agent a workflow or an agent?
5. How would you add a new workflow, and how do you stop the design from growing out of control?

## Done when

- [ ] `06-1-state-machine/` pushed; no key in any commit
- [ ] Order machine tests pass; all 5 scenarios run, with the step printed each round
- [ ] Folder README written, with the step diagram
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T06.1 written (`notes/T06_1_STATE_MACHINE.md`)
