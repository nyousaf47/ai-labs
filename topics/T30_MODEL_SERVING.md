# T30 — Model serving

Status: DRAFT. Refreshed before the topic starts.

**Goal:** serve an open model yourself, point the app at it with no code change, and know what it takes to serve models in production. Explain self-hosting vs APIs in an interview.

**Note:** vLLM is the common production server, but it needs a GPU for real speed. On a Mac it has only experimental CPU support, built from source. Use Ollama on the Mac for the build; learn vLLM from its docs.

## 1. Learn (1.5 h)

Read only the parts named.

- Ollama: the quickstart, linked from the docs home: https://docs.ollama.com/
- Ollama OpenAI compatibility: "Local server usage", "Endpoints", "Setting the local context size": https://docs.ollama.com/api/openai-compatibility
- vLLM: what it is fast and flexible with: https://docs.vllm.ai/en/latest/
- vLLM on CPU: "Requirements" (Apple Silicon: experimental, build from source): https://docs.vllm.ai/en/latest/getting_started/installation/cpu.html

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `30-model-serving/`.

1. Install Ollama and pull one small model. Chat with it in the terminal.
2. Point the app at `http://localhost:11434/v1` with the T01 provider switch. No code change.
3. Run the T12 evals: local model vs Groq. Table: scores, time to first token, tokens per second, memory used.
4. Try a smaller or more compressed (quantized) version of the same model. Compare quality and speed.
5. Load test: 5 users at once. Watch time per request grow. Write why (one request at a time vs batching).
6. Optional: build vLLM for CPU on the Mac and serve the same model. Compare with Ollama.
7. Cost sheet: a GPU server running 24/7 vs paying per token, for 1,000 conversations a day. Use official prices and say which.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`30-model-serving/README.md` (spoken, section by section):
- how the app switched to a local model
- local vs Groq: the table
- what quantization did
- when a client should self-host, and when not

## 4. Interview prep (45 min)

**Terms:** model serving, inference server, open-weight model, quantization, batching, continuous batching, throughput, GPU memory, KV cache, self-hosting.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. When would you self-host a model instead of using an API?
2. What is quantization, and what do you give up?
3. Why do inference servers batch requests?
4. What decides how many users one GPU can serve?
5. A client cannot send data outside their network. What do you propose?

## Done when

- [ ] `30-model-serving/` pushed; no key in any commit
- [ ] App ran on a local model; comparison table and cost sheet in the README
- [ ] Folder README written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T30 written (`notes/T30_MODEL_SERVING.md`)
