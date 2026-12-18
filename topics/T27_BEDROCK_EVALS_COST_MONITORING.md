# T27 — Bedrock evaluations, cost and monitoring

Status: DRAFT. Refreshed before the topic starts.

**Goal:** evaluate models and RAG with Bedrock's own tools, log every model call, and watch cost and speed in CloudWatch. Explain GenAI operations on AWS in an interview.

## 1. Learn (1.5 h)

Read only the parts named.

- Bedrock evaluations: "Model evaluation jobs that use a judge model", "RAG evaluations that use Large Language Models (LLMs)": https://docs.aws.amazon.com/bedrock/latest/userguide/evaluation.html
- Model invocation logging: "Set up an CloudWatch Logs destination", "Log entry format": https://docs.aws.amazon.com/bedrock/latest/userguide/model-invocation-logging.html
- Monitoring: "Monitor bedrock-runtime inference using CloudWatch metrics", "Diagnose InvocationLatency increases using output tokens per second (OTPS)", "Monitor Amazon Bedrock API calls using CloudTrail": https://docs.aws.amazon.com/bedrock/latest/userguide/monitoring.html
- Bedrock pricing: "Model Evaluation", batch and flex discounts: https://aws.amazon.com/bedrock/pricing/

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `27-bedrock-ops/`.

1. Put the T12 test set in S3 in the format Bedrock evaluation needs.
2. Run one model evaluation job with a judge model and one RAG evaluation job on the T24 Knowledge Base. Keep the test set small to keep cost low.
3. Compare Bedrock's scores with your DeepEval scores (T12). Where do they disagree?
4. Turn on model invocation logging to CloudWatch Logs. Find one call and read its tokens and time.
5. CloudWatch: dashboard and alarms for invocations, latency, throttles and tokens (reuse T21).
6. Cost: cost per conversation on Bedrock vs Groq, using your logs. Try batch inference pricing for the nightly eval.
7. Turn logging off and delete the jobs' outputs when done; check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`27-bedrock-ops/README.md` (spoken, section by section):
- Bedrock evaluation vs your own evals
- what invocation logs show, and the privacy risk in them
- the dashboard and alarms
- cost per conversation on Bedrock

## 4. Interview prep (45 min)

**Terms:** model evaluation job, RAG evaluation, judge model, invocation logging, CloudTrail, throttling, tokens per second, batch inference.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How do you evaluate and compare models on Bedrock?
2. What would you monitor for a Bedrock app?
3. Invocation logs hold prompts and answers. How do you keep them safe?
4. How do you cut Bedrock cost for work that does not need an instant answer?
5. How do you find out why a model call got slow?

## 5. Exam practice (1 h)

Domains 4 and 5, then one full set across all 5 domains. Score it and list weak areas for T28.

## Done when

- [ ] `27-bedrock-ops/` pushed; no key or account id in any commit
- [ ] Both evaluation jobs ran; scores compared in the README
- [ ] Logging off and outputs deleted; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T27 written (`notes/T27_BEDROCK_EVALS_COST_MONITORING.md`)
