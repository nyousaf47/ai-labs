# T08 — Voice basics: speech-to-text, text-to-speech, latency

Status: DRAFT. Refreshed before the topic starts.

**Goal:** build a voice turn by hand: audio in → text → LLM answer → audio out, and measure how long each step takes. Explain the voice pipeline and latency in an interview.

**Check at refresh:** the Groq Free plan limits for Whisper and Orpheus (the rate-limits page shows Developer plan numbers; see your own limits in the Groq console). Orpheus is a preview model: fine for learning, not for production.

## 1. Learn (45 min)

Read only the parts named.

- Groq speech-to-text: "Supported Models", "Which Whisper Model Should You Use?", "Audio File Limitations", "Using the API": https://console.groq.com/docs/speech-to-text
- Groq text-to-speech: "Supported Models", "Quick Start": https://console.groq.com/docs/text-to-speech
- Orpheus voices and limits (200 characters per request, WAV only): https://console.groq.com/docs/text-to-speech/orpheus
- Local speech-to-text: "Installation", "Usage": https://github.com/SYSTRAN/faster-whisper

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `08-voice-basics/`. Groq, plus one local model.

1. `samples/`: record 5 short customer questions as audio files (Voice Memos or QuickTime). One clear, one fast, one with background noise, one long, one with an order number.
2. `stt.py`: transcribe each file with `whisper-large-v3-turbo`. Print the text and the time taken. Check the order number came through correctly.
3. `stt_local.py`: the same files with faster-whisper on the Mac CPU. Compare time and accuracy.
4. `tts.py`: turn an answer into speech with Orpheus English. Split text longer than 200 characters into sentences first.
5. `voice_turn.py`: one full turn: audio → STT → LLM (T05 `/ask` logic) → TTS → play the reply. Print the time for each step and the total.
6. Make it faster: stream the LLM answer and start TTS on the first sentence. Measure time to first audio before and after.
7. `test_split.py`: pytest for the sentence splitter (no API call).

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`08-voice-basics/README.md` (spoken, section by section):
- the pipeline: STT → LLM → TTS, with your timing table
- cloud vs local speech-to-text: your speed and accuracy results
- why time to first audio matters more than total time
- what went wrong with noise, speed or numbers

## 4. Interview prep (45 min)

**Terms:** speech-to-text (STT), text-to-speech (TTS), voice pipeline, latency, time to first audio, word error rate, sentence streaming, sample rate.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. Walk me through how a voice agent works, from the user speaking to hearing a reply.
2. Where does latency come from in a voice agent, and how do you cut it?
3. What is a good response time for a voice agent, and why?
4. When would you run speech-to-text locally instead of in the cloud?
5. How do you handle numbers, names and order ids in voice?

## Done when

- [ ] `08-voice-basics/` pushed; no key or audio of other people in any commit
- [ ] Full voice turn works, with a timing table for each step
- [ ] Folder README written
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T08 written (`notes/T08_VOICE_BASICS.md`)
