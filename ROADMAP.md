# AI Labs — Roadmap

- **Status:** LOCKED. Propose changes one at a time, old vs new.
- **Target role:** Applied AI Solutions Architect. Also apply for Forward Deployed Engineer (FDE) and AI engineer roles for text and voice agents.
- **Starting point:** a full stack developer with no AI experience. Every topic is planned from that level.
- **Code:** two repos; the learner pushes.
  - **Product** (public): one growing app. Code the app keeps goes in `src/` in the right folder (`api/`, `services/`, `llm/`, `models/`, `prompts/`); its free tests go in `tests/`. `docs/PROJECT_STRUCTURE.md` explains every folder.
  - **Labs** (public, this repo): one folder per topic (`04-embeddings/`…) with the topic README and experiment scripts. Labs import the product as a package. T00–T03 were built before the split and stand alone.
  - Quality tests with real LLM calls go in the product's `evals/` from T12.

## How it works

- **Topics, not days.** At least one topic a day; do more if there is time.
- **Every topic has a plan** in `topics/` as `DRAFT`. Before a topic starts, its plan is refreshed (links checked, matched to the code built so far) and marked `LOCKED`. Plans stay in `topics/` as the record of each topic. When a topic is published, its folder (`NN-name/`) holds what was learned and built. Work through them one at a time.
- **Each topic:** learn → build → README → interview prep (→ exam practice in Sections B and C).
- **Understand every line.** Code is written in small pieces and explained line by line; the learner runs each piece and explains it back before moving on.
- **Local first, $0 cloud.** Build and test on the Mac. AWS only in the deploy topic at the end of a section, on the Free plan (no card), then `terraform destroy`. Never upgrade to the Paid plan.
- **Schedule, budget and progress:** each learner keeps their own, outside this repo.
- New terms go to `docs/GLOSSARY.md`, new questions to `docs/QUESTION_BANK.md`.
- **Lesson and notes:** each topic folder has a `LESSON.md` (every idea explained, with official links) and a `NOTES.md` (1–2 pages: ideas, diagram, key code, terms, model answers). At the end of each section, the notes become one print-ready PDF for a hard copy.

## Stack

| Part | Tool | Why |
|---|---|---|
| Language | Python | Most asked in FDE and AI architect posts |
| LLM calls | OpenAI Python SDK → Groq Free plan by default | Free; change `base_url` and the same code calls OpenAI, later Bedrock |
| Comparisons | The learner's own OpenAI and Anthropic API keys, if the learner chooses to | Only for short side-by-side tests; they cost per token |
| Embeddings | sentence-transformers on the Mac | Free; Groq's docs show no embeddings API |
| API keys | `.env` file, git-ignored | The repo is public: a key must never be committed |
| API | FastAPI | Standard Python API framework for AI services |
| Vector store | PostgreSQL + pgvector in Docker | Free locally; the same database runs on AWS Aurora later |
| Agents | Plain Python first (T06), state machine control (T06.1), then LangGraph (T07) | Learn what the framework hides, then use it |
| Voice | LiveKit Agents (T09–T11) | Open-source framework for real-time voice agents |
| Evals | pytest + DeepEval | Tests for normal code and for AI answers |
| Tracing | Langfuse (self-hosted in Docker) | Free locally; shows every LLM call, its tokens and cost |
| Infra | Docker, Terraform, GitHub Actions | Section B onwards |

LangChain is used only where LangGraph needs it. No other frameworks.

## Topics

| # | Topic |
|---|---|
| **A. AI foundations** (Mac, free) | |
| T00 | Python for full stack developers |
| T01 | LLM basics and first API call |
| T02 | Prompts and structured output |
| T03 | AI API with FastAPI and streaming |
| T04 | Embeddings and chunking (pgvector) |
| T05 | RAG retrieval: hybrid search, reranking, citations |
| T06 | Tool calling and the agent loop (plain Python) |
| T06.1 | State machines: control the agent (plain Python) |
| T07 | Agents with LangGraph: state, nodes, human handover |
| **A2. Voice agents** (free: LiveKit local, Groq speech; phone option checked at T11) | |
| T08 | Voice basics: speech-to-text, text-to-speech, latency |
| T09 | LiveKit Agents: give the T07 agent a voice |
| T10 | Interruptions, turn-taking, handover to a human |
| T11 | Phone calls (telephony) |
| **A3. Production quality** (text and voice) | |
| T12 | Evals: test set, recall@k, faithfulness, voice checks |
| T13 | Guardrails and prompt injection |
| T14 | Cost, speed and tracing |
| **B. AWS core** → exam SAA-C03 | |
| T15 | AWS foundations and IAM |
| T16 | Networking (VPC) with Terraform |
| T17 | Compute: Lambda, API Gateway, ECS |
| T18 | Storage: S3 |
| T19 | Databases: Aurora + pgvector, DynamoDB |
| T20 | Events: SQS, SNS, EventBridge |
| T21 | Monitoring, resilience, cost |
| T22 | Deploy to AWS + console session, review → **exam SAA-C03** |
| **C. AI on AWS** → exam AIP-C01 | |
| T23 | Bedrock models: switch the app to Bedrock |
| T24 | Bedrock Knowledge Bases |
| T25 | Agents on AWS: Bedrock models + AgentCore (docs only, Paid plan) |
| T26 | Bedrock Guardrails |
| T27 | Bedrock evaluations, cost and monitoring |
| T28 | Deploy to AWS + console session, review → **exam AIP-C01** |
| **D. Gaps employers list** |  |
| T29 | Kubernetes basics |
| T30 | Model serving |
| T31 | AI security (OWASP LLM Top 10) |
| T32 | Solution design doc + demo video |
| **E. Optional: Azure** → exam AI-103 (hands-on only with a no-card account) | |
| T33 | Azure foundations and Microsoft Foundry |
| T34 | Azure AI Search and RAG |
| T35 | Agents on Azure |
| T36 | Review → **exam AI-103** |
