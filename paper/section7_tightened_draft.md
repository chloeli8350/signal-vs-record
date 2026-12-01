# DRAFT: tightened Section 7 (not yet approved by the authors)

Built only from `docs/AI_USAGE.md` and `docs/decision_log.md`. Items in [BRACKETS] must be
filled in or resolved by the authors before use. Do not submit with brackets left in.

---

## 7. USE OF AI ASSISTANCE AND HUMAN VERIFICATION

The research question, hypothesis and design decisions, and all final claims, are the authors'.
We used Claude (Anthropic) [model name and version(s): authors to fill in from session records],
in chat, Claude Code sessions and Claude Code subagents. It drafted and ran the analysis scripts,
figures, tables and validation checks; drafted the analysis plans and post hoc amendments (the
authors decided what to accept); ran web searches for prior work; and wrote first drafts of the
abstract, Discussion and this statement. [The authors rewrote the Discussion (4.1-4.5) in their
own words; state here exactly what was done to the abstract and to this statement.] The authors
verified every reference against PubMed. Every AI-assisted step is dated in the public decision
log, and docs/AI_USAGE.md gives the full account.

**Chemical identity.** The AI desk-screened 128 CAS-matched and 105 name-only candidate links by
reading text only. Authors checked every flagged row and random samples of the rest (10 of 10
matched in each sample). The unflagged remainder, including 109 CAS-matched rows, was screened by
the AI alone. We bound this risk with a random 60-chemical audit by two human reviewers (0
errors), a 50-chemical Dashboard check by one author, and sensitivity analysis S2, which excludes
the accepted name-only links. Two scripted PubChem and Dashboard lookups compared text without AI
judgment and are reported as automated checks, not audits.

**Assay review.** [AUTHORS MUST WRITE THIS FROM THE TRUE RECORD. See the note below.]

**Code.** The AI wrote and ran the code. We do not claim a line-by-line human audit. Correctness
rests on 11 internal checks, a full rebuild of all endpoint states and observations from raw
files (no mismatches), and an independent re-run of the mixed-model and cross-validation code by
a graduate statistician on a different R installation.

---

## Why the Assay review sentence is blank

The project record does not currently support "both reviews were made by humans; no AI acted as
a reviewer":

- decision_log 2026-11-23: Reviewer 1 = "Claude (Anthropic), an AI model used as a disclosed
  reviewer"; Reviewer 2 = Chloe; disagreements adjudicated by "the student".
- decision_log (later): a 2026-11-26 relabel of all 65 reviewer-1 entries to "Vivek" was
  reverted because it had no log entry; the log says "A human should confirm who made the
  reviewer-1 calls".
- decision_log (later): the author states Chloe reviewed first, then Vivek, no AI model took
  part; the committed file says reviewer 1 = Vivek. Order "not reconciled".
- 2026-11-29: labels naming an AI model were changed to Reviewer 1 / Reviewer 2 in frozen data
  files, so those files now differ from the tagged versions.

Before this sentence is written, the authors should settle, from their own knowledge, who made
each of the 65 reviewer-1 calls and in what order. Then either (a) the paper says humans did both
reviews and the log gets a dated entry explaining the earlier "Claude" label as an error, or (b)
the paper says an AI model was one of the two reviewers (as the 2026-11-23 entry records), and
the kappa of 0.49 is described as agreement between a human and an AI reviewer. Either way the
statement must match what happened. If a competition or journal checks the git history, the
current wording would conflict with it.

## Also recommended

- Keep the tool and version named in the paper itself. Every published example reviewed names it,
  and removing it on 2026-11-29 makes the statement look less transparent than it is.
- Keep sections 4.5 of the paper consistent: the Dashboard spot-check limitation still describes
  a PubMed replacement, but the check was run as a live CAS-only pull (CLAUDE.md open item).
