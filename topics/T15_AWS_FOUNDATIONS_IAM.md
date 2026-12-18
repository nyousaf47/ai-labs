# T15 — AWS foundations and IAM

Status: DRAFT. Refreshed before the topic starts.

**Goal:** open a safe AWS account on the Free plan, lock it down, and control who can do what with IAM. Start SAA-C03 study. Explain IAM and the shared responsibility idea in an interview.

**Check at refresh:**
- Whether Free plan sign-up needs a card. The pages checked did not say. No card is allowed (the $0 rule in `ROADMAP.md`).
- The Free plan gives up to $200 credits and closes after 6 months or when credits run out. Sections B and C must fit in that window, so open the account only when T15 starts.
- Joining AWS Organizations or Control Tower moves the account to the Paid plan. Do not use them.

## 1. Learn (1–1.5 h)

Read only the parts named.

- SAA-C03 exam guide: "Exam content", "Content outline" (4 domains: secure 30%, resilient 26%, high-performing 24%, cost-optimized 20%; 65 questions, 130 min, pass 720): https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html
- Exam page (price 150 USD): https://aws.amazon.com/certification/certified-solutions-architect-associate/
- Free plan: "Free account plan", "Free Tier account plan comparison table": https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html
- Free Tier overview: "Compare the plans": https://aws.amazon.com/free/
- IAM best practices: "Require multi-factor authentication (MFA)", "Protect your root user credentials", "Require workloads to use temporary credentials", "Apply least-privilege permissions": https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html
- IAM Identity Center: "Why use IAM Identity Center?": https://docs.aws.amazon.com/singlesignon/latest/userguide/what-is.html
- AWS Budgets: "Best practices for AWS Budgets", "Creating a budget": https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `15-aws-foundations/`. Console and CLI; no Terraform yet.

1. Create the account on the Free plan. Turn on MFA for the root user. Never use root again after this step.
2. Create a budget at $1 with email alerts at 50% and 100%.
3. Set up IAM Identity Center with one admin user for yourself. Sign in with it and the AWS CLI (`aws sso login`). No long-lived access keys.
4. Write one IAM policy by hand: read-only access to one S3 bucket. Test it allows and denies what you expect with the policy simulator or the CLI.
5. Make a role with a trust policy, and assume it from the CLI. Print who you are (`aws sts get-caller-identity`) before and after.
6. `README.md`: a table of users, roles and policies you made, and why each exists.

Build in small pieces and explain each step out loud before committing. Never commit account ids, keys or ARNs with your account number.

## 3. Explain (30 min)

`15-aws-foundations/README.md` (spoken, section by section):
- how the account is protected: root, MFA, budget
- user vs role vs policy, with your own examples
- why no access keys: temporary credentials
- what the Free plan gives and how it ends

## 4. Interview prep (45 min)

**Terms:** IAM, user, group, role, policy, least privilege, MFA, root user, temporary credentials, trust policy, shared responsibility model, Free plan.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. What is the difference between an IAM user and a role?
2. How do you give an app access to AWS without storing keys?
3. What does least privilege mean in practice?
4. What does AWS secure, and what do you secure?
5. How do you stop a surprise AWS bill?

## 5. Exam practice (45 min)

Domain 1 (secure architectures): IAM questions in AWS Skill Builder exam prep (https://skillbuilder.aws/). Note every wrong answer and why.

## Done when

- [ ] Account on Free plan, root MFA on, budget alert set
- [ ] Identity Center sign-in works from the CLI; no access keys exist
- [ ] Policy and role tests written up in the README
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T15 written (`notes/T15_AWS_FOUNDATIONS_IAM.md`)
