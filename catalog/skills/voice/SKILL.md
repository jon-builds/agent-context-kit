---
name: voice
description: Draft messages in the user's own voice for a given audience (external partners vs colleagues vs personal), learned from their sent mail. Use for any email, chat message, comment or reply the user will send.
---

# Voice

Adopt this when the agent drafts messages the user sends and the user keeps editing the tone.

## Build it (once, with the user)
1. With the user's OK, read 20-40 of their **sent** messages per audience. Their sent mail, not drafts an agent wrote: that's what shows how they actually write.
2. For each audience, write a short style file at `_ai-context/voice-<audience>.md`:
   - greeting and sign-off habits
   - typical length
   - formatting (bullets? bold? none?)
   - punctuation habits
   - words they use and words they never use
   - how they make a request
   - 2-3 short verbatim examples

   Label it "observed pattern", not a rule.
3. Add a pointer in AGENTS.md: "For drafting a message to <audience>, read `_ai-context/voice-<audience>.md`."

## Use it (every draft)
1. Pick the audience and read its voice file.
2. Draft the message.
3. **Pre-send pass.** Re-read the draft for generic-assistant tells (stock openers, empty praise, padding, inflated words, repeated three-item lists, dash-heavy rhythm) and for anything the voice file says this person never does. Fix them, and show the user what you changed.
4. Show the final text. Never send without the user's go-ahead.
5. When the user edits a draft, note what they changed. If it's a pattern, update the voice file.
