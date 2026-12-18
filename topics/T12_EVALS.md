# T12 — Evals: test set, recall@k, faithfulness, voice checks

Status: DRAFT. Refreshed before the topic starts.

**Goal:** prove with numbers that the support agent works, and catch it when a change makes it worse. Explain how you evaluate RAG and agents in an interview.

**Check at refresh:** DeepEval has no Groq example. Its judge can be a custom model class (`DeepEvalBaseLLM`); test that a Groq model works as judge before building on it. DeepEval runs locally; no Confident AI account is needed.

## 1. Learn (1 h)

Read only the parts named.

- DeepEval quickstart: "Installation", "Create Your First Test Run": https://deepeval.com/docs/getting-started
- DeepEval metrics: "Quick Summary", "Choosing Your Metrics", "Configure LLM Judges": https://deepeval.com/docs/metrics-introduction
- Custom judge model: "Creating A Custom LLM", "JSON Confinement for Custom LLMs": https://deepeval.com/guides/guides-using-custom-llms
- Metrics: "Required Arguments", "How Is It Calculated?" on each:
  - https://deepeval.com/docs/metrics-faithfulness
  - https://deepeval.com/docs/metrics-contextual-recall
  - https://deepeval.com/docs/metrics-answer-relevancy
- pytest parametrize: "@pytest.mark.parametrize": https://docs.pytest.org/en/stable/how-to/parametrize.html
- LiveKit testing: "Choosing a tool", "What to test" (then the unit tests page it links): https://docs.livekit.io/agents/build/testing/

## 2. Build (3–4 h)

Code: product repo (`src/`, `tests/`). Lab folder: `12-evals/`. Groq as judge.

1. `testset.jsonl`: 30 cases from your T04 articles: question, expected answer, ids of the chunks that hold it. Include 5 not in the docs ("I don't know" expected) and 5 tricky ones.
2. `retrieval_eval.py`: recall@3 and recall@10 for vector, hybrid and hybrid + rerank (T05). No LLM needed. Print a table.
3. `judge.py`: a DeepEval custom model that calls Groq. Check it on 3 cases by hand before trusting it.
4. `test_rag.py`: pytest + DeepEval with faithfulness, contextual recall and answer relevancy over the test set. Set a pass threshold for each.
5. `test_agent.py`: 5 agent cases (T07): right tool called, right arguments, handover when asked.
6. Voice checks: LiveKit text-mode tests for the T10 agent: greets, reads order ids digit by digit, hands over on request.
7. Regression: change the prompt or chunk size on purpose, run the evals, and show the scores drop.
8. Save each run's scores with the date and git commit to `results/`.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`12-evals/README.md` (spoken, section by section):
- the test set: how you built it and what it covers
- retrieval scores for the three methods
- the judge metrics, and how much you trust the judge
- the regression you caught

## 4. Interview prep (45 min)

**Terms:** eval, test set, golden set, recall@k, precision@k, faithfulness, answer relevancy, contextual recall, LLM-as-a-judge, regression test, threshold.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How do you evaluate a RAG system?
2. What is recall@k, and why measure retrieval apart from the answer?
3. What is LLM-as-a-judge, and what are its risks?
4. How do you know a prompt change did not break anything?
5. How would you test a voice agent?
6. How do you build a test set when a client has no labelled data?

## Done when

- [ ] `12-evals/` pushed; no key in any commit
- [ ] Retrieval table and judge scores in the README; one regression caught
- [ ] Folder README written
- [ ] 6 questions answered out loud and checked against the model answers
- [ ] Notes for T12 written (`notes/T12_EVALS.md`)
