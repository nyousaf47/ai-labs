# T23 — Bedrock models: switch the app to Bedrock

Status: DRAFT. Refreshed before the topic starts.

**Goal:** call foundation models on Amazon Bedrock, switch the app from Groq to Bedrock with config only, and compare them with your evals. Start AIP-C01 study. Explain Bedrock and model choice in an interview.

**Check at refresh:** Bedrock is charged per token. It is on the Free plan, but check the credits left (T15) and set a small budget before calling it. Some models need a one-time use-case form or a Marketplace subscription on first call.

## 1. Learn (1.5 h)

Read only the parts named.

- AIP-C01 exam guide: "Exam content", "Content outline" (5 domains: model integration and data 31%, implementation 26%, safety and governance 20%, efficiency 12%, testing 11%; 75 questions, 180 min, pass 750): https://docs.aws.amazon.com/aws-certification/latest/ai-professional-01/ai-professional-01.html
- Exam page (AWS Certified Generative AI Developer – Professional, 300 USD): https://aws.amazon.com/certification/certified-generative-ai-developer-professional/
- Bedrock overview: "Quickstart", "Supported models": https://docs.aws.amazon.com/bedrock/latest/userguide/what-is-bedrock.html
- Model access: "Grant IAM permissions", "Manage model access using SDK and CLI": https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html
- Converse API: "Using the Converse API", "Request", "Response": https://docs.aws.amazon.com/bedrock/latest/userguide/conversation-inference.html
- Chat Completions API (OpenAI-compatible): "Chat Completions with the bedrock-runtime endpoint", "Create a chat completion", "Streaming": https://docs.aws.amazon.com/bedrock/latest/userguide/inference-chat-completions.html
- Prompt caching: "Types of prompt caching", "Supported models, Regions, and explicit caching limits": https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html
- Bedrock pricing: "Model Pricing" (on-demand, batch, flex): https://aws.amazon.com/bedrock/pricing/

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `23-bedrock-models/`.

1. IAM: a role that can invoke only the models you choose. Use it from the CLI.
2. `converse.py`: one call with boto3 and the Converse API. Print the answer and token usage.
3. `chat_completions.py`: the T01 code with only `base_url`, key and model changed to Bedrock's OpenAI-compatible endpoint. Same answer format as Groq.
4. Provider switch: the app picks Groq or Bedrock from `.env`, as in T01. No code change to switch.
5. Run the T12 evals with 2 Bedrock models and the Groq model. Table: scores, p95 time, cost per question.
6. Tool calling (T06) on Bedrock: does it work the same? Note any difference.
7. Try prompt caching on one model with a long system prompt. Measure the change.
8. Check the budget after the runs.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`23-bedrock-models/README.md` (spoken, section by section):
- what Bedrock is, and why a client might want it over a direct API
- Converse vs Chat Completions: when you would use each
- the comparison table and which model you would pick
- what caching changed

## 4. Interview prep (45 min)

**Terms:** foundation model, Amazon Bedrock, model access, Converse API, on-demand inference, batch inference, provisioned throughput, cross-Region inference, prompt caching, model selection.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Why use Bedrock instead of calling a model provider directly?
2. How do you choose a model for a client's use case?
3. How do you design an app so it can change models easily?
4. How do you control Bedrock cost?
5. What does on-demand vs batch vs provisioned mean?

## 5. Exam practice (45 min)

Domains 1 and 4: model selection, inference options and cost questions. Use the official AIP-C01 prep in Skill Builder (https://skillbuilder.aws/). Note every wrong answer and why.

## Done when

- [ ] `23-bedrock-models/` pushed; no key or account id in any commit
- [ ] App runs on Bedrock by config change only; comparison table in the README
- [ ] Budget checked
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T23 written (`notes/T23_BEDROCK_MODELS.md`)
