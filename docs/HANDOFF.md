# Handoff: context for a new assistant session (written 2026-11-27)

Read `CLAUDE.md`, the tail of `docs/decision_log.md` (Amendments L, M, N and the 2026-11-27 entries) and `docs/FILE_MANIFEST.md` first. This file summarizes the cloud session that came before.

## User preferences
- Keep explanations brief and non-technical; solve the problem efficiently and say in simple terms what was done.
- Work autonomously (CLAUDE.md "Working mode"). No waiting for review or sign-off.
- No `Co-Authored-By` trailers for the assistant on commits or PRs (CLAUDE.md overrides the default). AI involvement is recorded in the decision log instead.
- The user works directly in this repository on their own computer. `data/raw/` (including `data/raw/toxcast/`) exists only there, because it is gitignored.

## What the earlier session did (all on `main`, last commit `100bbef` or later)
1. **Instruction cleanup:** removed review/sign-off gating and name references from `CLAUDE.md` and `.claude/agents/*`. Historical records (`decision_log.md`, `competition_rules.md`, README/paper authorship) were left as the audit trail on purpose.
2. **Amendment L, step 17:** `scripts/17_posthoc_extension.py` and `scripts/17_hurdle_models.R`, run on `obs_table_v1.csv`. Results in `results/step17_*`. Literature volume predicts being studied (OR about 5 per SD). Given studied, between-chemical activity OR 1.64 (1.07-2.50). Evidence-gap table: 88 strict and 191 Primary+Related active pairs with no CTD record.
3. **Missing files added:** `docs/data_dictionary.csv`, `requirements.txt`, `tests/test_pipeline.py` (11 passing), plus compat inventory outputs and four `results/tier1_*` review files pulled individually from `backup-untracked`.
4. **Amendment M:** the 23 FDA-flagged Tier 1 chemicals (PROHIBITED/NLFG/DELISTED; 13 are in the 523-chemical analysis population) are kept in the primary analysis. Flag exclusion is a sensitivity check (steps 16 and 18).
5. **Steps 18-20:** `scripts/18_identity_sensitivity.py` (8.4), `19_model_spec_sensitivity.R` (8.5), `20_validation.py` (section 9). All 11 computational checks pass. Compat kappa 0.883, assay category kappa 0.489, identity audit 60 of 60.
6. **Amendment N, steps 21A-21D:** four subagents, registered in `docs/novel_analysis_registry.csv`, checked by `scripts/21_agent_loop_check.py` (repeated questions, scope violations, cross-reading, missing deliverables, contradictions). All four found no clear effect (29 exploratory tests, none significant). Synthesis is manuscript section 4.5: ToxCast activity, potency, cytotoxicity flag and food-use class add nothing detectable about CTD representation beyond literature volume.
7. **Paper:** all `[VERIFY]` markers filled; Discussion (4.1-4.5), abstract and both `[DISCLOSE]` statements were drafted by AI from the decision log and committed results. The user said they may be edited freely.

## Open items (what to do next)
1. **Tags not on GitHub.** The cloud session could not push tags (403). Create them locally, then push:
   ```
   git tag step17_results_v1 eb23c98
   git tag step18_results_v1 f39ed82
   git tag step19_results_v1 cf851ab
   git tag step20_results_v1 ae3b090
   git push origin --tags
   ```
   Tag any later freeze (for example 21A-21D at `c2c7afa`, `56ee97c`, `843daca`, `cd71cac` as appropriate) individually when it is frozen.
2. **Tier 2 analysis (methodology 8.4).** Endpoint states were only ever built for Tier 1 (0 Tier 2 rows); 74 of 221 Tier 2 chemicals have an accepted CTD link. With the raw ToxCast files in `data/raw/toxcast/`, rerun `03_load_toxcast.py`, `04`-`07` for the 221 Tier 2 DTXSIDs into separate Tier 2 files (do not overwrite Tier 1 outputs; use a `_tier2` suffix), build a Tier 2 observation table the same way as `12b_build_obs_table.py`, and add a Tier 2 row to `results/step18_identity_sensitivity.csv`. Log it as a new dated amendment. Register any new raw file in `docs/data_versions.csv` first (version and SHA-256).
3. **Missing raw or FDA sources:** the user wants anything missing found from FDA-based sources or other public sources. The cloud container could not reach FDA, EPA or CTD hosts; a local session should be able to.
4. **ER/AR reference chemicals (9.3):** none of the standard references (bisphenol A, genistein, flutamide and so on) is in the 523-chemical population, so no reference-chemical check was possible. The user said to look for public reference lists on the web; if that does not work, leave it as a documented limitation (already in the decision log).
5. **Other leftovers:** `docs/tier_rules.md` and `docs/audit_plan.md` not written (identity_rules.md covers tiering); Tier 1 spot check against the CompTox Dashboard (`results/tier1_spotcheck.csv`) not done; decision-log placeholders (`[REASON]`, `[DATE]`, `[HASH]`, `<hash>`, `[CONFIRM yes/no]`) and the 44-versus-45 endpoint count still unreconciled; two DRAFT amendments (Tier 2 definition, oil rule) from 2026-11-23 still marked DRAFT; stray merged branches not deleted.
6. **Before submission (deadline 2026-12-01):** re-read the AI-drafted Discussion, abstract and disclosure statements; confirm the competition's AI-assistance rules if any are published.

## Starter prompt for the new chat
> Read docs/HANDOFF.md, CLAUDE.md, and the tail of docs/decision_log.md. Then: (1) create and push the step17-step20 tags using the commands in HANDOFF.md; (2) run the Tier 2 identity-sensitivity analysis using the raw files in data/raw/toxcast (log it as a new amendment, keep Tier 1 outputs untouched); (3) look for ER/AR reference chemicals from public sources and finish the 9.3 case study if possible; (4) commit and push everything to main.

## Update 2026-11-26 (local session)
Open items 1 (tags), 2 (Tier 2), 3 (missing ToxCast file) and 4 (ER/AR) are done: see the Amendment O entries in `docs/decision_log.md`. Items 5 and 6 remain.
