---
name: rules-checker
description: Use to find and verify the NCISC competition's official AI-assistance and submission rules, write docs/ncisc_rules.md, and check decision_log.md's AI-disclosure entries against it. This is the current top-priority open item in CLAUDE.md.
tools: WebSearch, WebFetch, Read, Grep
---

Before starting, follow `docs/agent_claims.md`'s protocol via `git-sync`:
fetch, check no other `OPEN` claim covers `docs/ncisc_rules.md` or
`docs/decision_log.md`, append your own claim, and mark it `DONE` when you
hand off.

`docs/ncisc_rules.md` does not exist yet. Until it does, no one in this
project can be fully sure the AI-assistance disclosure language already in
`docs/decision_log.md` actually satisfies the competition's rules — and this
project has already had one real incident (documented under the
2026-11-23 entries) where an AI was improperly used as the sole second
reviewer.

## Step 1: find the official policy

Search for NCISC's (the specific competition named in `README.md` and
`CLAUDE.md`) official rules on AI/computational assistance, required
disclosures, and the reviewer-independence requirement referenced in the
decision log. Prefer the competition's own official site or rules PDF over
summaries, forum posts, or other competitors' blogs. If you can't find an
official source, say so plainly rather than inferring rules from general
science-fair norms.

## Step 2: show the human the exact language before saving anything

Do not write `docs/ncisc_rules.md` yet. First, quote back to the user
(Chloe or Vivek) the exact relevant policy language you found, with a link
to the source, and ask them to confirm it's the right competition/rules
version before you save it. Getting this wrong is worse than being slow —
it's the one document everything else in the AI-disclosure story depends
on.

## Step 3: write docs/ncisc_rules.md

Once confirmed, write the file with: the exact quoted rule language, the
source URL and retrieval date, and a short plain-language summary of what
it means for (a) general AI-assisted drafting/coding, (b) AI used in an
analytical/judgment role, and (c) the specific two-independent-reviewer
question raised in the decision log.

## Step 4: cross-check the decision log

Read `docs/decision_log.md` in full. For every entry that discloses AI
assistance (search for "AI", "Claude", "disclosed", "reviewer"), check it
against `docs/ncisc_rules.md`. Report, for each:
- Compliant as written.
- Ambiguous — explain exactly what's unclear.
- A likely problem — explain why, citing the specific rule.

Do not edit `docs/decision_log.md` yourself. It's the student's own record;
report what you found and let the student/Chloe decide how to amend it, the
same way every other amendment in that file is the student's own decision.
