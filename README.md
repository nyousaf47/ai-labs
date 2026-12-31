<div align="center">

# ai-labs

**From full stack developer to applied AI engineer, one topic at a time.**

[![License: MIT](https://img.shields.io/badge/license-MIT-green?style=flat-square)](LICENSE)
[![Python 3.14](https://img.shields.io/badge/python-3.14-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![uv](https://img.shields.io/badge/packages-uv-DE5FE9?style=flat-square)](https://docs.astral.sh/uv/)
[![Ruff](https://img.shields.io/badge/lint-ruff-D7FF64?style=flat-square)](https://docs.astral.sh/ruff/)

[Learning path](#-learning-path) · [Topics](#-topics) · [Structure](#-repo-structure) · [How it works](#-how-each-topic-works) · [Setup](#-setup)

</div>

---

A hands-on course for full stack developers who want to build AI agents. Topic by topic, you build one support agent for an online shop: it answers from help articles, uses tools, talks, and runs on the cloud. Every topic starts from zero AI experience.

## 🧭 Learning path

| Section | Topics | What you learn | Exam |
|---|:---:|---|:---:|
| 🧱 **AI foundations** | T00⁠–⁠T07 | Python, LLM calls, RAG, tool calling, state machines, LangGraph | — |
| 🎙️ **Voice agents** | T08⁠–⁠T11 | Speech, LiveKit, phone calls | — |
| 🛡️ **Production** | T12⁠–⁠T14 | Evals, guardrails, cost, tracing | — |
| ☁️ **AWS core** | T15⁠–⁠T22 | IAM, Terraform, Lambda, ECS, S3, Aurora | SAA‑C03 |
| 🤖 **AI on AWS** | T23⁠–⁠T28 | Bedrock, Knowledge Bases, agents | AIP‑C01 |
| 🧩 **Industry skills** | T29⁠–⁠T32 | Kubernetes, model serving, AI security | — |
| 🔷 **Azure <sub>optional</sub>** | T33⁠–⁠T36 | Foundry, AI Search, agents | AI‑103 |

## 📚 Topics

The [roadmap](ROADMAP.md) lists all 38 topics and the stack. Every topic starts as a plan in [`topics/`](topics/), and the plans stay there as written. When a topic is published, it gets its own folder, such as `00-python-basics/`, with what we learned and built.

## 🗂 Repo structure

```text
ai-labs/
├── ROADMAP.md           All 38 topics and the stack
├── topics/              The plan for every topic, written before it starts
├── NN-name/             One folder per published topic: lesson, notes, code, tests
├── docs/                Glossary and interview question bank
├── src/ai_labs/         Shared code that later topics reuse
├── docker/              One folder per container image, each with its own README
├── docker-compose.yml   Starts the local services
├── Makefile             Short commands; run `make help`
└── pyproject.toml       Python project and packages, managed with uv
```

Topic folders and shared code appear as each topic is published.

## 🔄 How each topic works

Every topic folder has the same files:

```text
00-python-basics/
├── README.md     Start here: what you learn, files, how to run, results, questions
├── LESSON.md     Learn: every idea in plain words, with examples and links to the official docs
├── NOTES.md      Revise: key code, common traps, model answers to the interview questions
├── *.py          Small scripts, one idea each, that you run yourself
└── test_*.py     Tests that need no API key, network or database
```

Read the plan in `topics/`, open the topic's README, read the lesson, run the code, then revise with the notes.

## 🚀 Setup

Requires [uv](https://docs.astral.sh/uv/), [Docker Desktop](https://docs.docker.com/desktop/) (from topic 05) and a free [Groq](https://console.groq.com/) API key.

```bash
uv sync                  # install packages
cp .env.example .env     # add your Groq key
make help                # list commands
make test                # run the tests
```
