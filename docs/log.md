# Change log (3 lines per change: what, why, what to check)

## 2026-11-23 — Step 2.2 ToxCast file inventory
- What: moved 6 ToxCast v4.3 files from the project root into data/raw/toxcast/; added scripts/03a_toxcast_inventory.R, results/toxcast_file_inventory.csv and toxcast_file_structure.csv; registered DB_release_README_SUMMARY.pdf in data_versions.csv; added a README cross-check section to docs/toxcast_fields.md.
- Why: raw files must not sit where they can be committed; every file needs a verified hash (rule 6); the README gives page references that back up the RN §6.3 cutoff and explain the AUG2024 filenames.
- Check: all 6 local files match data_versions.csv (qc-reviewer pass); the mc5-6 CSV and README_DSSTOX_TOXCAST.pdf are still missing on this machine; confirm the exact URL for the README PDF.

## 2026-11-23 — Merged partner's Parts 2.2-2.4 from origin/identity-rules
- What: merged commits 072f736, a89cc37, e269850 into claude-agents-run2; kept the partner's docs/toxcast_fields.md and added the README section to it; dropped my duplicate 2.4 script and draft tables (identical results) in favour of scripts/04_assay_annotation.py outputs.
- Why: one version of each step avoids two conflicting sets of files; the partner's 2.4 has more columns and was already shared.
- Check: an independent R rebuild gave the same 1,047 endpoint x human gene pairs, 178 non-human rows and 473 unmapped endpoints; 24 human-gene rows have a non-human test_system_organism and need a student rule before the A/B/C draft.

## 2026-11-23 — A. Tier 2 definition amended (DRAFT, awaiting student approval)
- What: identity_rules.md Tier 2 now means PROVISIONAL_FORMAT_MATCH or FDA_ALIAS_SUPPORTED, with a precedence line over Tier 1 criterion 3; salt/hydrate/isomer distinctions are flags only. Draft decision-log entry added.
- Why: student decision; the rule now matches the 221 Tier 2 rows already in the data.
- Check: tier counts unchanged (2,720 / 221 / 554); four open issues listed in the entry, the biggest being 1,570 Tier 1 rows with no name match to DSSTox.

## 2026-11-23 — B. Oil keyword rule justified (DRAFT, awaiting student approval)
- What: one-line oil justification added to identity_rules.md §5; draft decision-log entry with the name scan.
- Why: student decision to keep the 45 oil-only records in Tier 3; §5 requires a justified rule before "oil" can trigger Tier 3.
- Check: the flagged names (Chlorophyllin "Oil Soluble", mineral oil, epoxidized soybean oil, borderline fractions) and the "natural" wording.

## 2026-11-23 — C. Unfiltered cytotoxicity sensitivity analysis pre-specified
- What: second sensitivity analysis added to the 2026-11-22 cytotoxicity entry; singular wording and the script path (03_ → 07_) corrected; cytotox_crosswalk.md §6 updated.
- Why: student decision, so methodology §4.3/§8.2 and the decision log agree.
- Check: 07_cytotox_classify.py has no unfiltered column yet; add one (new column, nothing overwritten) when it next runs.

## 2026-11-26 — README brought up to date
- What: rewrote README.md: Parts 5-6 status and tags, v2 crosswalk counts (705 linked, 523 analysis population, 250 with human genes, 454/6,115 observations), full script run order 01-16, a "where to look first" table, open items.
- Why: the old README said Parts 5-6 were not started, that no association had been viewed, and used the superseded v1 population (426); none of that matched the repo.
- Check: every count in the README against results/funnel.csv, funnel_ctd_link_v2.csv and obs_table_counts.csv; that the step 16 post hoc note matches the decision log.

- 2026-11-29: Added docs/video_concept.md (draft storyboard for the NCISC video).
  Why: planning the project demo video. Check: numbers match the final paper before filming.

- 2026-11-29: Added video/ (Remotion project that renders the NCISC demo video from the real result files).
  Why: the project demo video. Check: the on-screen numbers match the paper, and that the Remotion license suits a student competition entry.

- 2026-11-29: Added a narrated, scored cinematic version of the demo video (video/src/Cinematic.tsx, video/scripts/).
  Why: a one-minute walkthrough of the paper for the competition. Check: the narration numbers match the paper, the photo credits are right, and your own voice or wording replaces the AI voice if you prefer.

- 2026-11-29: Added video "Reel" (9:16, 17.5 s) that follows the structure of the supplied reference reel, plus scripts/reel_audio.py.
  Why: the user asked for a paper video in that exact format. Check: narration wording, the photo credits (two CC BY-SA photos), and that the voice being AI-generated is disclosed.

- 2026-11-29: Layered the supplied music (from 7.0 s of the user-provided audio) onto the reel via video/scripts/reel_add_music.py.
  Why: the user asked for the original music track in the reel. Check: the music is third-party, so confirm you may post it; the earlier mix is kept as public/reel_audio_v1.mp3.

- 2026-11-29: Reel cleanup: removed the timeline panel, cut blur and zoom, new Bebas Neue captions in teal/orange/cream.
  Why: the user asked for a cleaner, more legible reel. Check: the aisle shots show shop brand names (incidental, sharp now).

- 2026-11-29: Second cut of the 1-minute NCISC video (Cinematic2): top bar removed, one graded teal/amber palette, brighter voice (af_sarah), plain-language script, fonts picked with seed 984.
  Why: the user asked for a clearer video that explains the project to someone who has only read the abstract. Check: narration against the abstract, photo credits, AI-voice disclosure.

- 2026-11-30: Third cut of the NCISC video (Cinematic3): 1.7x slower reveals, trails, halo rings, drifting dust, stabilised subject-tracking camera, cleaner edges (seamless split screen, full-frame grain, no outline boxes).
  Why: the user asked for slower, richer, steadier motion. Check: no text is cut off at the frame edge during camera moves.

- 2026-12-03: Added the final paper (`paper/conference_version.pdf`); renamed four stale drafts with `superseded_`; updated README, CLAUDE.md, manifest and portfolio index to match.
  Why: the user asked for the repo to be cleaned up using the final paper as reference. Check: the paper's numbers match `results/` (they do); `paper/manuscript.md` still has the older title and wording.
