# T20 — Events: SQS, SNS, EventBridge

Status: DRAFT. Refreshed before the topic starts.

**Goal:** move slow work out of the request path with queues and events: re-ingest articles when they change, and alert a human on handover. Explain decoupling in an interview.

## 1. Learn (1 h)

Read only the parts named.

- Amazon SQS: "Basic Amazon SQS architecture", "Message lifecycle", "Differences between Amazon SQS, Amazon MQ, and Amazon SNS": https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/welcome.html
- Amazon SNS: "How it works", "Common Amazon SNS scenarios": https://docs.aws.amazon.com/sns/latest/dg/welcome.html
- Amazon EventBridge: event buses, rules and Scheduler (the overview): https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-what-is.html

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `20-events/`; Terraform in the product repo's `infra/`.

1. Re-ingest flow: S3 article changed → event → SQS queue → Lambda that chunks and embeds only that article (T04, T18).
2. Dead-letter queue: a bad article fails 3 times and lands there. Check you can see why.
3. Idempotency: the same event twice must not make duplicate chunks.
4. Handover alert: the T07 handover publishes to an SNS topic; an email subscription receives the ticket summary.
5. EventBridge Scheduler: a nightly job that runs the T12 retrieval evals and stores the scores.
6. Draw the event flow for the README.
7. `terraform destroy` and check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`20-events/README.md` (spoken, section by section):
- the event flow picture
- queue vs topic vs event bus, with your examples
- what happens when a message fails
- why the re-ingest is safe to run twice

## 4. Interview prep (45 min)

**Terms:** decoupling, queue, topic, publish/subscribe, event bus, event rule, dead-letter queue, visibility timeout, idempotency, at-least-once delivery, fan-out.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. SQS vs SNS vs EventBridge: when do you use each?
2. How do you keep a RAG knowledge base up to date when documents change?
3. What is a dead-letter queue for?
4. Why must a queue consumer be idempotent?
5. How would you move slow LLM work out of a web request?

## 5. Exam practice (45 min)

Domains 2 and 3: SQS, SNS, EventBridge and decoupling questions in Skill Builder. Note every wrong answer and why.

## Done when

- [ ] `20-events/` pushed; no key or account id in any commit
- [ ] Re-ingest, DLQ, handover email and nightly eval all worked once
- [ ] Everything destroyed; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T20 written (`notes/T20_EVENTS_SQS_SNS_EVENTBRIDGE.md`)
