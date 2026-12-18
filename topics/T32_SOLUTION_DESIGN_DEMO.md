# T32 — Solution design doc + demo video

Status: DRAFT. Refreshed before the topic starts.

**Goal:** write the kind of solution design an Applied AI Solutions Architect hands a client, and record a short demo of the agent. These become your portfolio pieces.

## 1. Learn (1 h)

Read only the parts named.

- Well-Architected Generative AI Lens: "Scope", and the pillar list: https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html
- AWS architecture icons: "Drawing and diagramming tools" (download the icon package): https://aws.amazon.com/architecture/icons/

## 2. Build (1 day)

Code: product repo (`src/`, `tests/`). Lab folder: `32-solution-design/`.

1. Pick a made-up client: an online shop with a support team. Write their problem, goals and limits (budget, data rules, languages) in half a page. Do not use a real company.
2. `SOLUTION_DESIGN.md` (4–6 pages):
   - problem and success measures (from your T12 metrics)
   - architecture picture with AWS icons, text and voice paths
   - choices and trade-offs: model, RAG, agent framework, voice, hosting; each with the option you did not pick and why
   - security and guardrails (T13, T26, T31)
   - evals and monitoring (T12, T14, T27)
   - cost per month for 3 sizes of client (T14, T27 numbers)
   - rollout plan: pilot, measure, scale; and risks
3. One-page summary for a non-technical manager.
4. Demo video (5 min): the problem, a text chat with sources, a voice call with handover, the eval dashboard. Script first, then record.
5. Repo `README.md` at the top level: what the project is, the picture, links to each topic folder and the video.

Write each section of the doc yourself, spoken first, as before.

## 3. Explain (30 min)

Present the design out loud in 10 minutes, as to a client. Record it and listen back once.

## 4. Interview prep (1 h)

**Terms:** solution design, trade-off, non-functional requirements, pilot, success metric, stakeholder.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Walk me through a solution you designed, end to end.
2. How do you decide between RAG, fine-tuning and a bigger prompt?
3. How do you show a client that the AI is working?
4. What do you do in the first week with a new client?
5. Tell me about a trade-off you made and why.

## Done when

- [ ] `32-solution-design/` pushed; no key in any commit
- [ ] Design doc, one-page summary and demo video done
- [ ] Repo README links everything
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T32 written, and the Section D notes PDF built (`notes/pdf/`)
