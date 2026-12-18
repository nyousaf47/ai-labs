# T28 — Deploy to AWS + console session, review → exam AIP-C01

Status: DRAFT. Refreshed before the topic starts.

**Goal:** deploy the Bedrock version of the agent with the T22 pipeline, walk through it in the console, then pass AIP-C01. This topic may take several days.

**Check at refresh:** the Free plan end date and credits left (T15). If the account has closed or credits are gone, do the deploy as a Terraform plan only and say so.

## 1. Learn (45 min)

- AIP-C01 exam guide (again): "Content outline", all 5 domains: https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html
- Well-Architected Generative AI Lens: the scope and pillars: https://docs.aws.amazon.com/wellarchitected/latest/generative-ai-lens/generative-ai-lens.html

## 2. Build (1 day)

Code: product repo (`src/`, `tests/`). Lab folder: `28-deploy-bedrock/`; Terraform in the product repo's `infra/`.

1. Extend the T22 pipeline: Bedrock model access role, Knowledge Base (T24), guardrail (T26), invocation logging and alarms (T27).
2. Pipeline gate: Bedrock evals must pass before deploy.
3. Deploy, run the smoke test (`/ask` with sources, one blocked attack, one handover).
4. Console session (1 h): walk every Bedrock part in the console and explain it out loud, as if to a client. Record it for yourself.
5. Generative AI Lens review: one short paragraph per pillar for this app.
6. Destroy everything. Check the budget and that nothing is left.

## 3. Explain (30 min)

`28-deploy-bedrock/README.md` (spoken, section by section):
- the final Bedrock architecture picture
- what the pipeline checks before deploy
- your Generative AI Lens review
- the cost of one full deploy day

## 4. Interview prep (45 min)

**Terms:** Generative AI Lens, eval gate, model governance, responsible AI.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Walk me through your AI agent architecture on AWS, from the user to the model and back.
2. How do you stop a worse model or prompt from reaching production?
3. How do you govern which models and data an AI app can use?
4. A client wants this in their AWS account. What do you need from them, and what are the first two weeks?

## 5. Exam (several days)

1. Official AIP-C01 practice in Skill Builder. Target 80% or more before booking.
2. Review every wrong answer by domain; redo the weakest domain.
3. Book and take AIP-C01 (300 USD). Log the date and result in your progress log.

## Done when

- [ ] `28-deploy-bedrock/` pushed; no key, state file or account id in any commit
- [ ] Deploy with eval gate worked; console session done
- [ ] Everything destroyed; budget checked
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] AIP-C01 passed
- [ ] Notes for T28 written, and the Section C notes PDF built (`notes/pdf/`)
