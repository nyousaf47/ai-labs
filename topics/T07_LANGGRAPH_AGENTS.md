# T07 — Agents with LangGraph: state, nodes, human handover

Status: DRAFT. Refreshed before the topic starts.

**Goal:** rebuild the T06.1 agent (the loop and its step machine) as a LangGraph graph with saved state and a pause for a human. Explain graphs, state, checkpoints and human-in-the-loop in an interview.

## 1. Learn (1 h)

Read only the parts named.

- LangGraph overview: "Install", "Capabilities": https://docs.langchain.com/oss/python/langgraph/overview
- LangGraph quickstart: "Build the agent", steps 1–6 and 8 (skip LangSmith): https://docs.langchain.com/oss/python/langgraph/quickstart
- Graph API: "State", "Reducers", "Nodes", "Edges", "Recursion limit": https://docs.langchain.com/oss/python/langgraph/graph-api
- Persistence: "Quickstart", "Checkpointer vs. store": https://docs.langchain.com/oss/python/langgraph/persistence
- Interrupts: "Pause using interrupt", "Resuming interrupts", "Approve or reject", "Rules of interrupts": https://docs.langchain.com/oss/python/langgraph/interrupts
- Groq in LangChain: "Setup", "Instantiation", "Invocation": https://docs.langchain.com/oss/python/integrations/chat/groq
- Postgres checkpointer: "Usage": https://pypi.org/project/langgraph-checkpoint-postgres/

## 2. Build (3–4 h)

Code: product repo (`src/`, `tests/`). Lab folder: `07-langgraph/`. Groq, and the T04 database.

1. `graph_basic.py`: the T06 agent as a graph: state with messages and the T06.1 `step` field, a model node, a tool node, an edge that ends when there are no tool calls. Same 5 scenarios as T06.
2. `graph_routed.py`: add a triage node first (T02). Route by category: help question → RAG answer (T05), order → tools, angry or urgent → handover.
3. Memory: add the Postgres checkpointer. Use a `thread_id` per customer. Stop the script, start it again, and continue the same chat.
4. Human handover: before `create_ticket`, call `interrupt()` with the draft ticket. Resume with approve, edit or reject from the terminal.
5. Draw the graph as a picture and add it to the README.
6. `test_graph.py`: pytest for the routing function and one full run with a fake model.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`07-langgraph/README.md` (spoken, section by section):
- the graph picture: each node and edge in one line
- what LangGraph gave you that your T06 loop and T06.1 step machine did not, and what it hides
- how the chat survives a restart (checkpointer, thread id)
- how the human handover works

## 4. Interview prep (45 min)

**Terms:** graph, node, edge, conditional edge, state, reducer, checkpointer, thread, human-in-the-loop, interrupt, router.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Why use LangGraph instead of a hand-written loop?
2. What is state in an agent, and where is it stored?
3. How do you add a human approval step to an agent?
4. How would you route different requests to different flows?
5. What are the risks of agents in production, and how do you limit them?

## Done when

- [ ] `07-langgraph/` pushed; no key in any commit
- [ ] Routed graph runs all 5 scenarios; chat resumes after restart; handover pauses and resumes
- [ ] Folder README written, with the graph picture
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T07 written (`notes/T07_LANGGRAPH_AGENTS.md`)
