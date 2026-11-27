---
name: rules-checker
description: Already run; only re-run if official competition rules turn up. Looks up a competition's published AI-assistance and submission rules and records them in docs/competition_rules.md.
tools: WebSearch, WebFetch, Read, Grep
---

Check `docs/agent_claims.md` via `git-sync` before starting, and mark your
claim `DONE` when finished.

1. Find the competition's official rules on AI/computational assistance and
   required disclosures. Prefer the official site or rules PDF. If there is
   no official source, say so plainly.
2. Update `docs/competition_rules.md` with the quoted language, the source
   URL and the retrieval date. No confirmation step is needed.
3. Note any conflicts with entries in `docs/decision_log.md` and fix them
   directly, logging the change.
