# T09 — LiveKit Agents: give the T07 agent a voice

Status: DRAFT. Refreshed before the topic starts.

**Goal:** turn the support agent into a real-time voice agent with LiveKit, running free on the Mac. Explain how a real-time voice framework works in an interview.

**Free setup:** the agent's `console` mode runs in the terminal with no server. The LiveKit server runs locally in dev mode. LiveKit Cloud (Build plan) is optional; use it only if sign-up needs no card (check at refresh).

## 1. Learn (1 h)

Read only the parts named.

- LiveKit Agents introduction: "Framework overview", "How agents connect to LiveKit", "Key concepts": https://docs.livekit.io/agents/
- LiveKit Agents on GitHub: "Core concepts", "Simple voice agent", "Testing in terminal": https://github.com/livekit/agents
- Run LiveKit locally: "Install LiveKit Server", "Start the server in dev mode": https://docs.livekit.io/home/self-hosting/local/
- Groq plugins: "Installation", "Usage" for LLM, STT and TTS (use Orpheus voices; `playai-tts` is shut down):
  - https://docs.livekit.io/agents/models/llm/plugins/groq/
  - https://docs.livekit.io/agents/models/stt/plugins/groq/
  - https://docs.livekit.io/agents/models/tts/plugins/groq/
- Voice AI quickstart: "Run your agent", "Speak to your agent" (read for the flow; skip the Cloud steps): https://docs.livekit.io/agents/start/voice-ai/

## 2. Build (3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `09-livekit-voice/`.

1. Install `livekit-agents` with the Groq and Silero plugins. Keep keys in `.env`.
2. `agent.py`: a voice agent with Groq STT, LLM and TTS, Silero VAD, and the T02 support prompt. Run it with `python agent.py console` and talk to it.
3. Tools: add `get_order_status`, `search_help` and `create_ticket` from T06 as LiveKit function tools. Ask about an order by voice.
4. Start `livekit-server --dev` and run the agent in `dev` mode against it. Note what changes compared to console mode.
5. Logs: print each turn's text, tool calls and timings. Compare with your T08 timing table.
6. Voice prompt: rewrite the prompt for speech (short sentences, no lists or markdown, read order ids digit by digit). Compare before and after.
7. `test_tools.py`: the tool functions still pass their T06 tests.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`09-livekit-voice/README.md` (spoken, section by section):
- the parts: agent, session, room, STT, LLM, TTS, VAD
- console mode vs dev mode vs a real client
- how the T06 tools work by voice
- what you changed in the prompt for speech, and why

## 4. Interview prep (45 min)

**Terms:** real-time, WebRTC, room, participant, agent session, VAD, plugin, voice prompt.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Why use a framework like LiveKit instead of your own STT → LLM → TTS loop?
2. What is WebRTC, and why is it used for voice agents instead of plain HTTP?
3. How is a prompt for a voice agent different from a prompt for a chat agent?
4. How does a voice agent call tools, and how do you keep the user waiting well?
5. How would you swap the speech provider without changing the agent logic?

## Done when

- [ ] `09-livekit-voice/` pushed; no key in any commit
- [ ] Voice agent answers a help question and an order question in console mode
- [ ] Folder README written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T09 written (`notes/T09_LIVEKIT_AGENTS.md`)
