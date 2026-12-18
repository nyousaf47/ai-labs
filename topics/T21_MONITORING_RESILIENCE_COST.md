# T21 — Monitoring, resilience, cost

Status: DRAFT. Refreshed before the topic starts.

**Goal:** know when the app on AWS is broken or slow, design it to survive failures, and keep cost under control. Explain the Well-Architected pillars in an interview.

## 1. Learn (1.5 h)

Read only the parts named.

- Amazon CloudWatch: "Operational visibility with metrics, alarms, and dashboards", "Collect, store, and query logs": https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/WhatIsCloudWatch.html
- AWS Well-Architected Framework: the six pillars and "The role of the Well-Architected Framework": https://docs.aws.amazon.com/wellarchitected/latest/framework/welcome.html
- AWS Budgets (again): "Configuring budget actions": https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `21-monitoring/`; Terraform in the product repo's `infra/`.

1. Structured logs: the app writes JSON logs (request id, route, time taken, tokens, error). Query them with CloudWatch Logs Insights.
2. Custom metrics: LLM time, tokens per request, eval score from the T20 nightly job.
3. Alarms: error rate, p95 time, DLQ not empty. Each sends to the T20 SNS topic.
4. A dashboard with the metrics above.
5. Break it on purpose: wrong Groq key, then a slow tool. Check the alarm fires and the logs show why.
6. Resilience: write how the app handles one AZ down, Groq down (fallback model or clear message), and database paused.
7. Well-Architected review: one short paragraph per pillar for this app, with one thing to fix each.
8. `terraform destroy` and check the budget.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`21-monitoring/README.md` (spoken, section by section):
- what you log and measure, and why
- the break-it tests and what the alarms showed
- how the app survives failures
- your Well-Architected review

## 4. Interview prep (45 min)

**Terms:** metric, log, alarm, dashboard, p95 latency, RTO, RPO, Multi-AZ, fallback, Well-Architected Framework, cost allocation tags.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What would you monitor for an AI app in production?
2. How do you make an app survive an Availability Zone failure?
3. What do RTO and RPO mean? Give an example.
4. Name the Well-Architected pillars, and one thing each means for an AI app.
5. How do you keep AWS costs under control?

## 5. Exam practice (1 h)

All 4 domains: one full set of practice questions in Skill Builder. Score it and list weak areas for T22.

## Done when

- [ ] `21-monitoring/` pushed; no key or account id in any commit
- [ ] Alarms fired in the break-it tests; dashboard screenshot in the README
- [ ] Everything destroyed; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T21 written (`notes/T21_MONITORING_RESILIENCE_COST.md`)
