# AI usage in this project

This is the one place that describes what was created or done with AI help. The
tool used was Claude (Anthropic), in chat, Claude Code sessions and Claude Code
subagents. The paper's section 5 and its Methods (section 2.3) give the same
account for readers of the paper. Other files do not repeat it, with the
exceptions listed under "Where else AI appears".

## What AI created

| Area | What AI did | What the authors did |
|---|---|---|
| Pipeline code (`scripts/`) | Drafted and ran the scripts, including all post hoc steps 17-35, the figure and table builders and `paper/build_pdf.py`. Steps 21a-21d were designed and written by four subagents (`docs/novel_analysis_registry.csv`). | Set the research question and hypothesis, chose which analyses to keep, and ran or approved the freeze points. No separate human line-by-line audit of all code is claimed. |
| Validation | Wrote the 11 computational checks (`scripts/20_validation.py`, `tests/`) and the reproduction check (step 22). | Reviewed the results. |
| Analysis plans and amendments | Drafted Amendments L, N, P and Q, and the draft entries for the Tier 2 definition and the oil rule, at the authors' direction. | Decided what to accept. |
| Identity screening | Desk-screened 128 CAS-matched chemicals whose names differed (flagged 9) and 105 name-only rescue candidates, reading file text only. Also ran an automated PubChem lookup (step 34, no judgment involved) and a desk review of name equivalence for the 28 differing names in the 50-chemical sample (step 30). | V.M. checked all 9 flagged rows and a random 10 of the other 119 (10 of 10 matched). C.L. verified every flagged rescue row and a random 10 of the rest. The other rows were AI-screened only. Two human reviewers audited a random 60 chemicals (0 errors). C.L. checked the 50-chemical sample on the CompTox Dashboard. |
| Assay review and compatibility labels | None. | Both authors, with V.M. adjudicating disagreements (see the open item below). |
| Manuscript | Wrote first drafts of the abstract and Discussion and the AI-use statement, formatted the tables and figures, and made the wording and structure edits after external review (2026-11-29). | The authors state they rewrote the Discussion (4.1-4.5) in their own words. They verified the references from PubMed, set the claims and approved the text. |
| Documents | Drafted `docs/project_plan.md`, `paper/project_plan.md`, `docs/portfolio_index.md`, `docs/literature_review.md` (web searches), `docs/discussion_model_example.md`, `docs/FILE_MANIFEST.md` updates, `docs/agent_claims.md` and `docs/HANDOFF.md`. | Review and edit. |

The dated entries in `docs/decision_log.md` say when each piece was done and
what had been viewed at the time. That log is append-only, so it keeps the
original attribution lines.

## Data columns that carry AI labels

These are data, not comments, so they are left as they were created:

- `results/ctd_crosswalk_review.csv` (`note`) and
  `data/processed/dsstox_ctd_chem_crosswalk_v2.csv` (`evidence`): 109 rows marked
  as desk-screened only and not individually verified by a student.
- `results/step30_audit_sample_check.csv` and `results/tier1_audit_sample_50.csv`
  columns starting `ai_`: the desk review of name equivalence. The `reviewer1`
  and `reviewer2` columns of `tier1_audit_sample_50.csv` are empty.
- `results/assay_review_reviewer2.csv` (`reviewer2_reason`, 65 rows, prefixed
  "[AI reviewer]") and `data/processed/assay_eligibility_v1.csv`
  (`reviewed_by`, 65 rows, "AI model + Chloe; adjudicated by student").

## Tool name in older files

Until 2026-11-29 the tool name (Claude) appeared in the data files above, in
`docs/data_versions.csv`, in the paper, in the planning documents and in the
assistant's own instruction files. On that date it was replaced by "AI model" or
"the AI assistant" in those places, and is named only here (and in the decision
log, which is append-only). Only those name tokens changed; no analysis column
or value did. The earlier wording is in the git history before the commit that
made the change.

## Open item: assay-review labels

The three assay-review files named above still say an AI model was one of the two
reviewers of the 65 endpoints. The authors state that both reviewers were human
(Vivek and Chloe), and the paper says so; `docs/decision_log.md` (2026-11-27
entries) records the correction, and an unreconciled difference about which
author reviewed first. The old labels were left in the frozen files rather than
edited. The authors should confirm which statement is right and, if the paper's
is, add a note to these files' entries explaining the old labels.

## Where else AI appears

- `paper/manuscript.md` (sections 2.3 and 5), `paper/project_plan.md`, and the
  manuscript Word file: the paper's own disclosure (it says an AI assistant was
  used and points here for the tool and the full account).
- `docs/decision_log.md`: attribution lines in older entries (append-only).
- `docs/competition_rules.md`: records that the competition publishes no AI rules.
- Tool configuration, not analysis: `CLAUDE.md`, `.claude/agents/`,
  `docs/agent_claims.md`, `docs/HANDOFF.md`, `scripts/git-hooks/`.
- Usage examples inside `scripts/python/merge_reviews.py` and
  `scripts/05b_finalize_eligibility.py` still show the original reviewer labels.
