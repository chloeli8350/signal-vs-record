# Methodology recheck (second pass)

Scope: read-only check of the repo against `paper/ncisc_revision/06_final_paper.md`. Written 2026-12-02. Evidence is given as file paths and exact quotes. "NOT FOUND" means I searched and found no record.

## 1. Staleness of `01_methodology_summary.md`

`01_methodology_summary.md` was created in commit `931d12d` (2026-12-01 06:30:23 UTC). Since then, `git log --oneline` shows these commits on this branch: `561217c`, `d42ca34` (paper work, 2026-12-01), `b8cdf18`, `4204854` (2026-12-02), and `5150189` (2026-12-02 02:01, adds only `build_conference.py` and the `input/conference_final_version_1.*` files).

`git diff --stat 931d12d HEAD -- scripts results data/processed docs ':!paper/ncisc_revision'` gives exactly two files:

- `docs/agent_claims.md` (1 line changed: the OPEN claim row was closed).
- `docs/decision_log.md` (+16 lines: three dated entries, 2026-12-01 "NCISC research-paper reformatting", 2026-12-02 "Author decisions", 2026-12-02 "AI disclosure shortened").

No file under `scripts/`, `results/` or `data/processed/` changed. **Nothing changed that could alter a number in `06_final_paper.md`.** `origin/main` has nothing newer (its diff against HEAD outside `paper/ncisc_revision/` is only those same 17 lines).

Two notes:

- The 2026-12-02 decision-log entries change what the summary should say about provenance. They record the authors' request to name "Claude 3.5 Sonnet" and say "no model version is recorded in the repository" (see section 3).
- `paper/ncisc_revision/input/conference_final_version_1.pdf` and `.txt` (new, 2026-12-02 01:59) are a newer author-supplied conference version. The newest commit (`5150189`) added them. Its Section 7 differs from the one in `06_final_paper.md`, so the two should be reconciled before submission.

One error in `01_methodology_summary.md` line 169: "R 4.4 for step 14 ... (decision log)". The decision log says nothing about step 14's R version. See section 2.

## 2. Software versions actually used

### R

| Item | What the repo says | Source |
|---|---|---|
| Step 26 (`step26_*`) | R 4.3.3 | `docs/decision_log.md` line 436: "R 4.3.3 here; the step 14 models reproduced to within 0.00002 (`results/step26_repro_check.csv`)" |
| Step 14 (`step14_*`) | **NOT FOUND.** The step 26 script says the original run used a different R: `scripts/26_attention_models.R` line 81, "reproduction check against step 14 (R version here differs from the original run)". | |
| Step 27 (`step27_*`) | **NOT FOUND.** No entry names an R version. The step 27 results entry (decision log line 519 onward) names none. Same cloud session and day as step 26, so R 4.3.3 is likely but not recorded. | |
| Independent reproduction (2026-11-30) | "system R 4.3.3, lme4 1.1.35, survival 3.5.8, sandwich 3.1.0, not the versions pinned in `renv.lock`" (decision log line 747; `docs/STATISTICAL_REVIEW_PACKET.md` lines 115-117). Three files changed by at most about 0.1%. | |
| Only R 4.4 hit | `paper/manuscript.md` at commit `9bc5747` (chloeli8350, 2026-11-26): "All analyses used Python 3.11 and R 4.4; code, seeds and intermediate tables are in the project repository." This was an author draft sentence. Claude later removed it (decision log 2026-11-27 "Final-scan fixes": "This step used R 4.3.3" also removed). It is the only hint of step 14's R, with no patch version and no package versions. | |
| lme4 / survival / sandwich / pROC for steps 14, 26, 27 | **NOT FOUND** as run-time records. The only versions recorded are those from the reproduction run above. | |

Package use, from the scripts:

- `scripts/14_exploratory_model.R`, `26_attention_models.R` and `27_class_adjusted.R` call only `library(lme4)`. The chemical-clustered logistic SEs are hand-coded (`cluster_logit`, base R). AUC is hand-coded. pROC is not used.
- `survival` and `sandwich` are loaded only in `scripts/19_model_spec_sensitivity.R`, not in steps 14, 26 or 27.

### renv.lock

`renv.lock` declares `"R": {"Version": "4.6.1"}` and contains **one package, renv 1.3.1**. It has no lme4, survival or sandwich. It was created by VivekM234 at initial setup (`d08785d`, 2026-11-22) and its R and package content never changed. `renv/settings.json` has `"snapshot.type": "implicit"` and `"r.version": null`.

- "R 4.6.1" is therefore probably the R on that student machine on 2026-11-22. I cannot verify that R 4.6.1 exists (see the release-year table).
- It is not evidence of which R ran step 14. Step 14 was committed by chloeli8350 on 2026-11-25.
- `README.md` line 78 ("pinned R package versions"), `CLAUDE.md` ("R dependencies pinned via `renv`") and `STATISTICAL_REVIEW_PACKET.md` ("`renv::restore()` installs them") are all wrong about it. `06_final_paper.md` Data and code availability already says "R package versions are recorded in the decision log but are not pinned in renv.lock". That sentence is accurate, but the recorded versions are only the 4.3.3 set.

### Python

- `requirements.txt` (added by Claude in `ac88bc3`, 2026-11-27, after step 13): matplotlib 3.11.2, numpy 2.5.3, openpyxl 3.1.5, pandas 3.0.5, pyarrow 26.0.1, pytest 9.1.1, scikit-learn 1.9.1, scipy 1.18.1, statsmodels 0.15.0.
- No record says these are the versions that produced step 13 (2026-11-25, a student machine). In this sandbox, `pip list` shows matplotlib 3.11.2, numpy 2.5.3, openpyxl 3.1.5 and pandas 3.0.5, so the pins look like a freeze of a cloud session's environment. The other five pins are not installed here.
- Python version: the only statements are "Python 3.11 or newer" (`docs/tasks.md` line 18, a plan) and the author draft "Python 3.11" quoted above. **No run-time record for steps 13, 28, 34 or 35.** This sandbox has Python 3.13.18, but that is a different session.
- Step 13's own header: "Needs only numpy + pandas (no scipy)".

### What the paper should say about R

Current text: "in R (R Core Team, 2024)" with reference "R Core Team. 2024. R: A Language and Environment for Statistical Computing."

Recommendation:

1. Name the version that is recorded. For example: "Mixed models were fitted with lme4 1.1.35 (Bates et al., 2015) in R 4.3.3 (R Core Team, 2024)".
2. Restrict that statement to steps 26 and the independent reproduction, where the log documents it. Step 27 is probably the same environment but undocumented.
3. Add one honest sentence: the version used for the original step 14 run was not recorded, and the repo's renv.lock lists R 4.6.1 but no analysis packages. Step 14 results reproduced under R 4.3.3 to within 0.00002 (step 26 check) and within 0.1% in the independent run.
4. Do not claim renv-pinned R environments. Do not cite R 4.6.1.

R release years (from memory; **UNVERIFIED**, check at r-project.org before use):

| Version | Release year |
|---|---|
| 4.3.3 | 2024 (Feb 2024) |
| 4.4.0 / 4.4.1 / 4.4.2 | 2024 |
| 4.4.3 | 2025 (Feb 2025) |
| 4.5.x | 2025 |
| 4.6.0 | 2026 (April 2026, expected) |
| 4.6.1 | 2026 (probably mid-2026) |

So "R Core Team, 2024" matches R 4.3.3. If the authors want to cite R 4.4.x or 4.6.x, change the year accordingly.

## 3. AI and model provenance

Searches covered:

- Working tree: every file except `renv/` and `.git/`.
- Git history (`git log --all`): author, committer, `%B` bodies, trailers, and `-S` pickaxe for sonnet, opus, haiku, claude-3, "Claude 3", "Claude Sonnet", "Claude Opus".
- `.claude/agents/*`, `docs/data_versions.csv` (and its history), `results/`, `data/processed/`, `video/`.

**No Claude model name or version is recorded anywhere in the repository or its history, outside the authors' own request of 2026-12-02.**

Hits and non-hits:

| Where | Date | Exact string | Meaning |
|---|---|---|---|
| `docs/decision_log.md` line 779 (commit `b8cdf18`) | 2026-12-02 | "The authors asked for the AI disclosure to say the AI was used 'strictly' for script refinement, formatting and language editing, naming the model as Claude 3.5 Sonnet. ... no model version is recorded in the repository." | Only occurrence of any model version. It is an author request recorded by the assistant, not a provenance record. |
| `docs/AI_USAGE.md` line 4 | n/a | "The tool used was Claude (Anthropic), in chat, Claude Code sessions and Claude Code subagents." | Product name only, no version. |
| `docs/decision_log.md` (49 lines with "Claude") | 2026-11-23 to 2026-12-02 | e.g. "AI involvement: plan and code drafted by Claude."; "Reviewer 1: Claude (Anthropic), an AI model used as a disclosed reviewer." (line 43) | No version in any of them. |
| Git author on 103 commits | first 2026-11-27 00:40:27 UTC (`2c51a6b`), last 2026-12-02 | `Claude <noreply@anthropic.com>` | No version. Commits by day: 39 on 11-27, 2 on 11-28, 38 on 11-29, 13 on 11-30, 9 on 12-01, 3 on 12-02. |
| Trailers (`Co-Authored-By`, `Claude-Session`, "Generated with") | n/a | **NOT FOUND** in any commit body | `CLAUDE.md` forbids them: "no `Co-Authored-By` trailers naming the assistant". |
| Branch names | n/a | `claude/exciting-fermi-yy52gy` (local and origin) | Session slug only. Merged branches seen in the log include `claude/relaxed-carson-m60zwb`, `claude/focused-wozniak-fhgvla`, `claude/determined-cray-2f7r78` and `claude/bold-hawking-m7a751`. No model. |
| `docs/log.md` line 9, `docs/agent_claims.md` | 2026-11-23 / 2026-11-26 | "merged ... into claude-agents-run2"; "chat session (manual)" | Earlier AI use began in chat and in a `claude-agents-run2` branch before the first Claude-authored commit. No version. |
| Commit `6e8b270` (chloeli8350) | 2026-11-23 16:04 | "merged independent reviews (Claude AI + Chloe)" | Product label only. Later corrected (see section 4). |
| `docs/data_versions.csv` history | to 2026-11-29 | "retrieved by Claude on the student machine" (replaced by commit `b4b8451`) | No version. |
| `.claude/agents/*.md` | n/a | No `model:` field. Only "No `Co-Authored-By` trailers" lines. | NOT FOUND |
| `video/` | n/a | "AI (Claude) assisted with disclosed review and drafting steps" | Product name only. `claude-animation-skills` is an animation kit, not a model. |
| `results/`, `data/processed/` CSVs | n/a | `ai_*` columns, "AI desk review" | No model names. |

Note: this agent's own system prompt names the model as Sonnet 5.5 (`claude-sonnet-5-5`). That is the current session only. It does not establish which model(s) did the 2026-11-23 to 2026-12-01 work, and the repo does not record that. The paper should not name a version unless the authors can document it (for example from claude.ai session records). Naming "Claude 3.5 Sonnet" would be unsupported by the repo.

## 4. Claims in Methods (Section 2) and AI use, contributions, acknowledgments (Sections 7-8) that the repo cannot support, or that rest on author statements

`06_final_paper.md` numbers these as the unnumbered sections "Use of AI assistance and human verification", "Author contributions" and "Acknowledgments". Section 2 is Methods.

**Section 2 (Methods)**

1. 2.3 / 2.4 / Section 7, "dual independent reviews of all 65 sampled endpoints": rests on author statements. The repo history labelled reviewer 1 as Claude (`docs/decision_log.md` line 43: "Reviewer 1: Claude (Anthropic), an AI model used as a disclosed reviewer"; commit `6e8b270` "Claude AI + Chloe"). Line 354 then says "Per the author: the reviewer-1 calls ... were made by Vivek ... No AI model was an assay reviewer." Lines 386 and 396: the author says Chloe reviewed first, then Vivek, while the file labels reviewer 1 = Vivek; "labels are not reconciled". Also `docs/AI_USAGE.md` ("Assay review labels") and line 657: "The authors state that both assay reviewers were human."
2. 2.3, "agreed on 43 of 65 endpoints, Cohen's κ = 0.49": the counts are in the repo (`results/assay_review_final.csv`). Who the reviewers were is the author-statement problem in item 1.
3. 2.4, "one reviewer's labels were made blind to the other's": `docs/compatibility_rationale.md` line 5, "He labeled blind, without seeing Chloe's labels." It is an author statement and cannot be verified from files.
4. 2.2, "a dual-reviewer audit of 60 linked chemicals found 0 errors": reviewer columns are in `results/identity_audit_v2_final.csv` (`label_reviewer1_first_pass`, `label_reviewer2_first_pass`). Reviewer independence and identities are author-attested. The log lists 6 first-pass "unsure" labels.
5. 2.2, "one author checked 50 chemicals against the live EPA CompTox Chemicals Dashboard (48 matched, 2 unsure polymers)": decision log line 627, "Author-reported, not in the repo". Line 663: the completed form was later supplied and saved as `results/audit_forms/identity_audit_reviewer1_completed.xlsx`. Line 664: "The date of the review itself is not recorded in the form."
6. 2.2, "Dashboard CAS number agreed for all 80": only the 50-chemical pull is a result file I verified (`results/tier1_audit_sample_50_dashboard_pull.csv`). The 30-chemical spot check is described in `CLAUDE.md` as "run as a live pull (CAS only)". `scripts/34_dashboard_lookup.py` needs `CTX_API_KEY`, and its documented output `results/step34_dashboard_lookup.csv` is **not in `results/`**. `results/tier1_spotcheck.csv` and `tier1_dashboard_pull.csv` exist, but I did not verify the 80 against them.
7. 2.2, "An AI assistant screened candidate name links; humans verified all flagged rows and random samples": `docs/AI_USAGE.md` says "The other rows were AI-screened only". The paper's phrasing is accurate, but the unverified remainder is not stated. Verification rests on author statements (V.M. checked 9 flagged plus 10 of 119; C.L. verified every flagged rescue row plus 10 of the rest).
8. 2.6, "The primary comparison, the permutation null, and the sensitivity analyses listed as pre-specified ... were specified in the decision log before any activity-CTD comparison was run": the log supports "before step 13", but Amendments F-J were "committed together ... after scripts 12, 12b and 12c had been run" (decision log line 183; marginal counts viewed). The freeze tags were created in batches after the fact: `CLAUDE.md` gives `analysis_plan_v1`/`compat_v1`/`obs_table_v1` all at 2026-11-25 22:01:30. Timing therefore rests on commit order and author attestation, not on tags. Amendment G's proposal was made after seeing marginal counts and was then rejected (line 191).
9. 2.8, "CTD data were not examined before endpoint classification and identity tiering were frozen": the log says "No CTD results were viewed before this freeze" (lines 48, 58). It is an author statement with batch-created tags.
10. 2.8, "A graduate statistician independently re-ran ... on a different R installation and reproduced the reported estimates": decision log line 747, "The authors had a person outside the project re-run ...". Line 748: "The reviewer's name and role are not recorded here". The re-run's own outputs are not committed beyond the packet's summary table. The reproduction used R 4.3.3, not the 4.6.1 in `renv.lock`.
11. 2.7 / 2.9, software (R version, package versions): see section 2 above. Versions for steps 14 and 27 and all Python steps are not recorded.
12. 2.9, bootstrap and "repeated cross-validation fold assignments" and "refitted bootstrap": the 100-fold-assignment and refit-bootstrap results are only printed by `scripts/35_auc_replication_check.py` and recorded in the decision log (line 617), not saved to `results/`. The paper's Data availability statement already admits this. The refit bootstrap used 300 resamples. The paper's Section 2.9 says "1,000 resamples, without refitting" for the main interval.
13. 2.1, "files obtained in November 2026": dates for FDA and DSSTox files are "added" timestamps in `docs/data_log_raw.txt` (2026-11-21), not source-reported dates. `data_versions.csv` notes say "download_date = file modification date on local disk".

**Sections 7 and 8 (AI use, contributions, acknowledgments)**

14. "The authors designed the study, conducted all manual reviews and adjudications, and finalized the manuscript": author statement. See item 1 for the reviewer-attribution conflict. `docs/AI_USAGE.md` makes the same claim.
15. "All AI-assisted steps are logged in the repository's decision log": overstated. Early AI use was in chat and in a `claude-agents-run2` branch (`docs/log.md`), the tool name was stripped from data files on 2026-11-29 (`docs/AI_USAGE.md`, "Tool name in older files"), and `docs/AI_USAGE.md` says "No separate human line-by-line audit of all code is claimed."
16. "(Claude, Anthropic)": product only. No version or dates of model use recorded (section 3). The authors' request for "strictly" script refinement, formatting and language editing is contradicted by `docs/AI_USAGE.md` (the AI drafted and ran steps 17-35, screened identity links and drafted text).
17. "dual independent reviews of ... all 19 assay-class labels (one blinded, with adjudication)": author-attested (item 3). The adjudicator was V.M. (`docs/AI_USAGE.md`: "with V.M. adjudicating disagreements"). The compat file is the paper's source for 18/19.
18. "independent re-run of model and cross-validation code by a graduate statistician": item 10.
19. Author contributions: "The two authors designed the study, set the research question and hypothesis, carried out the assay and compatibility reviews and adjudications": author statement. Also a placeholder remains: "[AUTHORS TO COMPLETE: individual contribution of each author ...]". "no laboratory or institutional data-science support": author statement, NOT FOUND in the repo.
20. Author contributions and Acknowledgments, "mentorship from Dr. Jayasundara": the repo has only the log entry "Added an Acknowledgments section naming the mentor, Dr. Jayasundara (first name and affiliation still needed)" (line 417). The mentor's role and consent are NOT FOUND in repo.
21. Acknowledgments, "a graduate student in statistics at the University of North Carolina at Chapel Hill": affiliation and status appear only in the paper's text and the log's description of it. Name and role are "deliberately not recorded in this repository".
22. Title page, "Green Level High School, Cary, North Carolina": decision log line 350, "Institution: Green Level High School (per the author)". City and state not in the repo.
