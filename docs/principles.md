# Principles: why the vault works the way it does

Each rule in the vault's `AGENTS.md` exists because of a specific failure. Knowing the failure helps you keep the rule when it's inconvenient.

## 1. The agent keeps the living docs current
**Failure it prevents:** the agent does the work, but the status note still says "in progress" three weeks later. Next session, it confidently reports stale state.
**The rule:** an action that makes a living doc stale updates that doc before the agent finishes, without being asked.

## 2. Corrections propagate, then get codified
**Failure:** you fix a wrong fact in one note. It survives in four others and comes back on the next sync, from the same bad source.
**The rule:** fix every copy, paraphrases included, with a dated marker. Then fix the cause: an alias entry for a mangled name, or a rule for a wrong assumption. A vault that learns from corrections is what "self-improving" means in practice.

## 3. The vault is a cache, not the truth
**Failure:** "the ticket is still open," says the vault. It was closed last Tuesday.
**The rule:** any load-bearing fact about current external state is checked against the live source before it's reported or acted on. Live wins, and the vault gets corrected. If the source is unreachable, the fact is reported as unverified. Historical context (what was decided in a past meeting) doesn't need re-checking.

## 4. Meeting evidence is explicit
**Failure:** an AI meeting summary drops a "not" and records that someone criticised a colleague, when they said the opposite. That claim now shapes how you walk into your next conversation with both of them. Summaries are good at topics and action items, and bad at *who said what about whom*: that's exactly where a summariser resolves ambiguity by guessing. It also invents agreement that never happened.
**The rule:** every meeting records its evidence level (`transcript | summary | notes | account`), and no claim about a person is written from a stronger source than the meeting has. Hedging ("X or Y said...") is a red flag, not a safe middle: it means an ambiguity wasn't resolved.

## 5. Scripts own anything deterministic
**Failure:** the model works out a date in its head, gets it wrong, and the wrong date looks exactly like a right one.
**The rule:** arithmetic, dates, dedup, drift detection and git belong in scripts. The model handles judgment and writing. The higher the stakes of a number, the stricter this gets (see `catalog/skills/tracker`).

## 6. One router, pointers not content
**Failure:** the instructions file grows to hold everything, then gets too long to read reliably, so the agent skims it.
**The rule:** `AGENTS.md` is an index ("for X, read Y"). Long context lives in its own note, loaded only when the topic comes up.

## 7. Living docs stay small
**Failure:** `active-context.md` passes 200KB of history and stops being loadable in one read.
**The rule:** keep the current and previous week, and rotate the rest to append-only archives. Archives are for investigating the past, never for current state.

## 8. Grow by friction
**Failure:** day one ships twelve skills, four hooks and a scheduler. Nobody understands it, and it rots.
**The rule:** start with `sync` and `correct`. A procedure becomes a skill after it's been done by hand 2-3 times. A check becomes a script once the drift it catches has actually happened. The `catalog/` folder holds templates for that moment.

## 9. Portable by construction
**Failure:** everything lives in one vendor's config format, so switching tools means starting over.
**The rule:** markdown procedures, standard-library scripts, and adapters thin enough to rewrite in five minutes. See `portability.md`.
