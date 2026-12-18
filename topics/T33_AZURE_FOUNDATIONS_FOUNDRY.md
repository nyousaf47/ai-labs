# T33 — Azure foundations and Microsoft Foundry

Status: DRAFT. Refreshed before the topic starts.

**Goal:** learn how Azure is organised and what Microsoft Foundry offers, and map it to what you built on AWS. Start AI-103 study.

**Open check before this section (no card allowed):**
- The Azure free account ($200 credit for 30 days, 12 months of free services) needs a credit or debit card at sign-up.
- Azure for Students needs no card ($100 credit for 12 months) but needs a school email.
- If neither is possible, Section E is docs, exam study and the exam sandbox only, with no hands-on. Say so in interviews.

## 1. Learn (1.5 h)

Read only the parts named.

- AI-103 exam page (Microsoft Certified: Azure AI Apps and Agents Developer Associate; 100 min, pass 700): https://learn.microsoft.com/en-us/credentials/certifications/exams/ai-103/
- AI-103 study guide: "Skills at a glance" (plan and manage 25–30%, generative AI and agents 30–35%, vision 10–15%, text analysis 10–15%, information extraction 10–15%): https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103
- Azure free account: "Compare account types", "FAQ": https://azure.microsoft.com/en-us/free/
- Azure for Students: "Overview", "FAQ": https://azure.microsoft.com/en-us/free/students
- Microsoft Foundry: "What you can build", "Choose your developer surface", "Evolution of Foundry" (old names: Azure AI Studio, Azure AI Foundry): https://learn.microsoft.com/en-us/azure/ai-foundry/what-is-azure-ai-foundry
- Azure RBAC: "How Azure RBAC works" (security principal, role definition, scope, role assignment): https://learn.microsoft.com/en-us/azure/role-based-access-control/overview

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `33-azure-foundry/`.

If hands-on is possible:
1. A resource group and a Foundry project. A spending alert at the lowest amount.
2. Deploy one chat model. Call it from the T01 code with the provider switch (Azure OpenAI endpoint and key in `.env`).
3. Give the app access with a role assignment, not a key, if supported.
4. Run the T12 evals on it. Add a column to your model table.
5. Delete the resource group.

If not: write the steps above as a plan with the exact services, roles and settings from the docs.

Either way: `AWS_TO_AZURE.md`: a table mapping every AWS service you used to its Azure version.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`33-azure-foundry/README.md` (spoken, section by section):
- how Azure is organised: subscription, resource group, resource
- what Foundry is
- Azure RBAC vs AWS IAM
- the AWS-to-Azure table

## 4. Interview prep (45 min)

**Terms:** subscription, resource group, Azure RBAC, role assignment, managed identity, Microsoft Foundry, Foundry project, model deployment.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How is Azure organised compared with AWS?
2. What is Microsoft Foundry, and what would you use it for?
3. How does an app on Azure get access to a model without a key?
4. A client is on Azure, not AWS. What changes in your design?

## 5. Exam practice (45 min)

Domain "Plan and manage an Azure AI solution": the Microsoft Learn practice assessment linked from the exam page. Note every wrong answer and why.

## Done when

- [ ] `33-azure-foundry/` pushed; no key or subscription id in any commit
- [ ] Hands-on done or written as a plan; AWS-to-Azure table written
- [ ] Resource group deleted (if created)
- [ ] 4 questions answered out loud and checked against the model answers
- [ ] Notes for T33 written (`notes/T33_AZURE_FOUNDATIONS_FOUNDRY.md`)
