# T10 — Interruptions, turn-taking, handover to a human

Status: DRAFT. Refreshed before the topic starts.

**Goal:** make the voice agent feel natural: know when the user has finished, stop when interrupted, and hand over to a human when needed. Explain turn detection and handover in an interview.

## 1. Learn (45 min)

Read only the parts named.

- Turns overview: "Turn detection" (all parts), "Interruptions", "False interruptions", "Session events": https://docs.livekit.io/agents/build/turns/
- Workflows: "Core constructs", "Choosing a pattern", "Best practices": https://docs.livekit.io/agents/build/workflows/
- LiveKit Agents on GitHub: "Multi-agent handoff": https://github.com/livekit/agents

Note: the turn detector's `v1-mini` runs on the Mac CPU (about 300 MB of memory). The full `v1` runs on LiveKit's servers, so use `v1-mini`.

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `10-turns-handover/`. Builds on T09.

1. Test script: 6 spoken tests (long pause mid-sentence, "umm", reading an order number slowly, interrupting the agent, a cough while it talks, saying "yes" while it talks).
2. Run all 6 with VAD only. Write down what goes wrong.
3. Add the local turn detector (`v1-mini`). Run the 6 tests again and compare.
4. Tune interruptions: minimum speech before the agent stops, and false-interruption handling. Run the tests again.
5. Handover: two agents. The support agent hands over to a "handover" agent when the user asks for a person, is angry twice, or a tool fails. The handover agent collects name and callback number, confirms them back, and creates a ticket.
6. Pass context in the handover: the summary of the chat goes with it, so the user does not repeat themselves.
7. Log session events (user started, stopped, interrupted) to a file for each test call.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`10-turns-handover/README.md` (spoken, section by section):
- VAD only vs turn detector: your 6-test results table
- what you tuned for interruptions, and why
- the handover flow and what context is passed
- one problem you could not fix yet

## 4. Interview prep (45 min)

**Terms:** turn-taking, end of turn, endpointing, turn detector, barge-in, interruption, false interruption, handoff, human handover.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How does a voice agent know the user has finished speaking?
2. What happens when the user interrupts the agent? How do you handle it?
3. When should a voice agent hand over to a human?
4. How do you hand over without the customer repeating everything?
5. A client says the agent cuts people off. How do you debug it?

## Done when

- [ ] `10-turns-handover/` pushed; no key in any commit
- [ ] 6 tests run three ways, results in the README
- [ ] Handover works with the chat summary passed on
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T10 written (`notes/T10_TURNS_INTERRUPTIONS_HANDOVER.md`)
