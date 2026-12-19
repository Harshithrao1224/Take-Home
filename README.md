# Take-Home — Client Auto-Replies

**One command:** `python3 auto_reply.py` → reads `data/client-inbox.json`, writes `output.json`.
**Tests:** `python3 -m pytest tests/ -q` (or `python3 -m unittest` style asserts via pytest).

No API key or external service is used — this v1 is deterministic and rule-based, so every routing decision is explainable from the `matched_signals` in the output.

## What it does
For every email: **classify → draft a reply → route it.**
- Safe, repetitive categories (hours/location, pricing info, booking, status, general info) get a drafted reply marked `auto_send`.
- Sensitive categories (refunds, complaints/anger, legal/GDPR, payment disputes, account security, cancellations) and anything unrecognised are marked `human_review` with a holding draft ready — **never auto-sent**.
- Every input email produces exactly one output record; nothing is silently skipped.

## Client note
You asked for auto-replies to every email. I built that pipeline, with one deliberate pushback: auto-sending to *everything* is risky. A cheerful template in reply to a refund demand, a legal notice, or an angry customer can create the exact escalation you were trying to avoid — and once sent, it can't be unsent.

So v1 auto-sends only the safe, repetitive questions where a template is genuinely helpful, and routes everything sensitive to your team with a draft already written, so a human just reviews and sends. You still get the speed on the bulk of the inbox, without the tail risk.

**Next steps I'd propose:** (1) run it in shadow mode for a week — drafts only, your team approves — and measure agreement; (2) replace/augment the keyword rules with an LLM classifier + confidence threshold, keeping the same human-review gate; (3) plug in your real knowledge base (hours, pricing, policies) so drafts contain real answers instead of placeholders; (4) add a review queue UI and feedback loop so corrections improve the system; (5) at ~1,800 emails/week this rule-based version costs effectively nothing to run — an LLM version would be roughly a few cents per email, dominated by model calls, so we'd gate those to ambiguous cases only.

## Where I stopped
v1 is a local script + sample inbox + tests. No live mailbox integration, no real sending, no LLM calls yet — those are the shadow-mode steps above.
