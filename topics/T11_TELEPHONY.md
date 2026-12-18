# T11 — Phone calls (telephony)

Status: DRAFT. Refreshed before the topic starts.

**Goal:** let a customer reach the voice agent by phone, and transfer the call to a human. Explain SIP, trunks and call flows in an interview.

**Open check before this topic (no card allowed):**
- **LiveKit Cloud Build plan:** $0, with 1 free US local number and 50 inbound minutes a month. The pricing page does not say whether a card is needed. Check at sign-up.
- **Twilio free trial:** no card needed, 75 voice minutes, 30 days. It gives a shared trial number, calls only to and from up to 5 verified numbers, and plays a trial message.
- Both numbers are US numbers. Calling them from outside the US costs the caller. Check a free way to call in (a SIP or web softphone) at refresh.
- If neither works free, do this topic with the concepts and a local SIP test only, and say so in interviews.

## 1. Learn (1 h)

Read only the parts named.

- LiveKit telephony: "Overview", "Key concepts" (trunks, dispatch rules), "LiveKit Phone Numbers", "Service architecture": https://docs.livekit.io/sip/
- LiveKit pricing: "Telephony" rows of the Build plan: https://livekit.com/pricing
- Twilio trial: "What you get with your Twilio trial", "Trial restrictions": https://www.twilio.com/docs/usage/trials

## 2. Build (2–3 h)

Code: product repo (`src/`, `tests/`). Lab folder: `11-telephony/`. Builds on T10.

1. Pick the free option from the check above. Write the choice and why in the README.
2. Set up the number, an inbound trunk and a dispatch rule that sends calls to your agent.
3. Call the agent. Run the 6 tests from T10 over the phone and note what is different (audio quality, delay).
4. Phone prompt: greet first, read ids digit by digit, confirm the callback number.
5. Transfer: when the handover agent finishes, transfer the call (or, if transfer is not free, end with a ticket and a callback promise).
6. Call log: save caller number (masked), start, end, length and outcome for each call.
7. Draw the call flow (caller → number → SIP trunk → LiveKit room → agent → handover) for the README.

Build in small pieces and explain each piece out loud before committing.

## 3. Explain (30 min)

`11-telephony/README.md` (spoken, section by section):
- the call flow picture, step by step
- which free option you used and its limits
- phone vs browser: what changed in your tests
- how transfer or callback works

## 4. Interview prep (45 min)

**Terms:** telephony, PSTN, SIP, SIP trunk, inbound call, outbound call, dispatch rule, call transfer, warm transfer, cold transfer, DTMF.

**Questions:** answer out loud, then check them against the model answers in the notes.
1. How does a phone call reach an AI voice agent?
2. What is a SIP trunk?
3. Warm vs cold transfer: what is the difference, and when do you use each?
4. Phone audio is worse than browser audio. What do you change?
5. What do you log for each call, and what must you not log?

## Done when

- [ ] `11-telephony/` pushed; no key or real phone number in any commit
- [ ] A phone call reaches the agent (or the reason it could not be free is written down)
- [ ] Folder README written, with the call flow picture
- [ ] 5 questions answered out loud and checked against the model answers
- [ ] Notes for T11 written (`notes/T11_TELEPHONY.md`)
