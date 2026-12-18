# T22 — Deploy to AWS + console session, review → exam SAA-C03

Status: DRAFT. Refreshed before the topic starts.

**Goal:** deploy the whole app from GitHub with one pipeline, walk through it in the console, then pass SAA-C03. This topic may take several days.

## 1. Learn (1 h)

Read only the parts named.

- GitHub Actions OIDC to AWS: "Adding the identity provider to AWS", "Configuring the role and trust policy", "Updating your GitHub Actions workflow": https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws
- SAA-C03 exam guide (again): "Content outline", and the service list: https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html

## 2. Build (1 day)

Code: product repo (`src/`, `tests/`). Lab folder: `22-deploy/`; Terraform in the product repo's `infra/`.

1. Terraform state in an S3 bucket with locking, so the pipeline and your Mac share it.
2. GitHub Actions: tests and T12 evals on every pull request; on merge, build the image, push to ECR, `terraform apply`. AWS access through OIDC only: no keys in GitHub.
3. A manual `destroy` workflow. Run apply and destroy once each from GitHub.
4. Deploy the full app: compute (T17), S3 (T18), Aurora and DynamoDB (T19), events (T20), alarms (T21).
5. Smoke test after deploy: `/health`, one `/ask` with sources, one handover email.
6. Console session (1 h): walk every part in the console and explain it out loud, as if to a client. Record it for yourself.
7. Destroy everything. Check the budget and that nothing is left (no running databases, no IPs, no load balancers).

## 3. Explain (30 min)

`22-deploy/README.md` (spoken, section by section):
- the final architecture picture
- the pipeline: what runs on a pull request and on merge
- how GitHub gets AWS access without keys
- the cost of one full deploy day

## 4. Interview prep (45 min)

**Terms:** CI/CD, pipeline, OIDC, remote state, state locking, smoke test, blue/green deployment, rollback.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Walk me through the architecture of your AI support agent on AWS.
2. How does your pipeline deploy without storing AWS keys?
3. How would you roll back a bad deploy?
4. How do you stop a bad prompt change from reaching production?
5. What would you change to run this for a real client with 10,000 users?

## 5. Exam (several days)

1. Two full practice exams in Skill Builder. Target: 80% or more on both before booking.
2. Review every wrong answer by domain; redo the weakest domain's questions.
3. Book and take SAA-C03 (150 USD). Log the date and result in your progress log.

## Done when

- [ ] `22-deploy/` pushed; no key, state file or account id in any commit
- [ ] Full deploy and destroy from GitHub worked; console session done
- [ ] Everything destroyed; budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] SAA-C03 passed
- [ ] Notes for T22 written, and the Section B notes PDF built (`notes/pdf/`)
