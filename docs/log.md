# Change log (3 lines per change: what, why, what to check)

## 2026-11-23 — Step 2.2 ToxCast file inventory
- What: moved 6 ToxCast v4.3 files from the project root into data/raw/toxcast/; added scripts/03a_toxcast_inventory.R, results/toxcast_file_inventory.csv and toxcast_file_structure.csv; registered DB_release_README_SUMMARY.pdf in data_versions.csv; added a README cross-check section to docs/toxcast_fields.md.
- Why: raw files must not sit where they can be committed; every file needs a verified hash (rule 6); the README gives page references that back up the RN §6.3 cutoff and explain the AUG2024 filenames.
- Check: all 6 local files match data_versions.csv (qc-reviewer pass); the mc5-6 CSV and README_DSSTOX_TOXCAST.pdf are still missing on this machine; confirm the exact URL for the README PDF.

## 2026-11-23 — Merged partner's Parts 2.2-2.4 from origin/identity-rules
- What: merged commits 072f736, a89cc37, e269850 into claude-agents-run2; kept the partner's docs/toxcast_fields.md and added the README section to it; dropped my duplicate 2.4 script and draft tables (identical results) in favour of scripts/04_assay_annotation.py outputs.
- Why: one version of each step avoids two conflicting sets of files; the partner's 2.4 has more columns and was already shared.
- Check: an independent R rebuild gave the same 1,047 endpoint x human gene pairs, 178 non-human rows and 473 unmapped endpoints; 24 human-gene rows have a non-human test_system_organism and need a student rule before the A/B/C draft.
