NCISC ToxCast–CTD Project: Step-by-Step Execution Guide
Exact steps, data sources, cleaning rules, code and GitHub layout for the revised methodology
How to use this guide
This guide turns the 34-page revised methodology into things you actually do, in order. Every part names the methodology section it implements (Sec. 2.2, Sec. 4.4, and so on), what to download or run, what the output file is called, and what to commit to GitHub.
Three conventions:
FREEZE marks a point where you tag the repository and never change the file again without writing a dated entry in the decision log. These freezes are what make the study pre-specified, so respect them.
VERIFY marks a detail about an outside file (column names, file names, field values) that I could not confirm from the actual files. Open the file you download and check it before you code against it. Do not assume.
Guide numbers are my planning suggestions, not requirements from NCISC or the protocol.
You already have dsstox_integrated_master.csv (3,495 CAS records linking FDA food-substance records to DSSTox), so you do not need to re-download the FDA lists. Your starting point is Part 1.
Python does the data work. R does the primary mixed model (it has the most reliable cross-classified logistic mixed-model tools). If you prefer one language, you can do everything in R.

Part 0. Setup before touching data (Day 1)
Step 0.1 Read the NCISC rules
Find the official rules page and copy into docs/ncisc_rules.md: eligibility, team size and collaboration limits, mentor and AI-assistance disclosure requirements, format, word or page limits, deadline.
Write the deadline at the top of the file. Count backwards from it to set your real Day 10.
Note exactly what the entrant must do personally. Everything the entrant will be asked about at judging (the crosswalk, the model, the interpretation) should be done or fully understood by the entrant.
Step 0.2 Install the tools
Python 3.11 or newer. Packages: pandas, numpy, scipy, statsmodels, matplotlib, pyarrow, openpyxl, scikit-learn (for Cohen's kappa), pytest.
R 4.3 or newer. Packages: lme4, glmmTMB, sandwich, lmtest, survival, broom.mixed, dplyr, readr, ggplot2.
Export the environments so the other person can recreate them:
pip freeze > requirements.txt
R -e "renv::init(); renv::snapshot()"
Step 0.3 Create the GitHub repository
On github.com click New repository. Name it ncisc-toxcast-ctd. Add a README and a Python .gitignore. Make it private until you are ready to share.
Add the second person under Settings > Collaborators.
Clone it and create this folder structure (empty folders need a .gitkeep file to be tracked):
ncisc-toxcast-ctd/
  README.md
  requirements.txt
  renv.lock
  .gitignore
  data/
    raw/          NOT committed (large). Download scripts and checksums ARE committed.
    interim/      NOT committed if bigger than about 50 MB
    processed/    small final tables ARE committed (CSV)
  docs/
    ncisc_rules.md
    data_versions.csv
    decision_log.md
    data_dictionary.csv
    tier_rules.md
    toxcast_fields.md
    assay_eligibility_rules.md
    assay_families.md
    cytotox_crosswalk.md
    compatibility_rationale.md
    audit_plan.md
  scripts/
    01_profile_chemicals.py
    02_tier_chemicals.py
    03_load_toxcast.py
    04_assay_annotation.py
    05_assay_eligibility.py
    06_toxcast_endpoint_states.py
    07_load_ctd.py
    08_chemical_crosswalk.py
    09_compatibility_and_outcome.py
    10_activity_measure.py
    11_build_pair_dataset.py
    12_feasibility.py
    13_models.R
    14_sensitivity.R
    15_er_ar_case_study.py
    16_audit_sampling.py
    17_figures.py
  results/
  figures/
  paper/
  tests/
Add these lines to .gitignore so raw data is never committed. GitHub blocks files over 100 MB and warns above 50 MB, and raw invitroDB and CTD files will exceed that:
data/raw/
data/interim/
*.gz
*.zip
*.sql
Branch rules: each person works on their own branch (git checkout -b name/task), opens a pull request, and the other person reviews and merges. The review is also part of your quality control.
Step 0.4 Create the three control files
docs/data_versions.csv (Sec. 2.3, 2.5, 13). Columns: source_name, release_or_version, release_date, source_url, download_date, local_filename, sha256, downloaded_by, notes. Add a row for every file you download, the same day you download it.
To get a checksum:
sha256sum filename            # Mac or Linux
certutil -hashfile filename SHA256     # Windows
docs/decision_log.md. One entry per decision: date, what was decided, why, who, which steps it affects, and whether it was made before looking at any ToxCast-versus-CTD association result. Start numbering at 1.
docs/data_dictionary.csv (Sec. 6). Columns: column_name, type, allowed_values, definition, source_step. Fill it in with the pair-level dataset columns from Part 7 now, so both people code against the same names even before the data exists.
Step 0.5 First commit
Commit the folders, the three control files and ncisc_rules.md. Message: Initial structure and control files.

Part 1. Chemical identity and the study population (Sec. 2.1, 2.2, 3) (Days 1 to 2)
Step 1.1 Profile the file you already have
Place dsstox_integrated_master.csv in data/raw/ (not committed). Run scripts/01_profile_chemicals.py:
import pandas as pd
df = pd.read_csv('data/raw/dsstox_integrated_master.csv', dtype=str)
print(df.shape)
print(df.columns.tolist())
print(df.isna().sum())
for col in df.columns:
    print(col, df[col].nunique())
Write down: number of rows, number of unique CAS values, number of unique DTXSIDs, which columns hold name, CAS, DTXSID, source database, source record ID, and (if present) DSSTox substance type. VERIFY the exact column names in your file. Save the profile to results/chemicals_profile.csv.
Step 1.2 Clean the identifiers
CAS format. Strip whitespace, replace stray unicode dashes with -, and check the pattern digits-2 digits-1 digit. Then validate the CAS check digit:
import re
def valid_cas(s):
    if not isinstance(s, str):
        return False
    s = s.strip().replace('\u2013', '-')
    if not re.fullmatch(r'[0-9]{2,7}-[0-9]{2}-[0-9]', s):
        return False
    digits = s.replace('-', '')
    body, check = digits[:-1], int(digits[-1])
    total = sum((i + 1) * int(d) for i, d in enumerate(reversed(body)))
    return total % 10 == check
Add columns cas_clean and cas_valid. Do not delete invalid rows. Flag them and report the count.
DTXSID format. Valid IDs start with DTXSID followed by digits. Flag any that do not.
Keep the original value in a separate column. Never overwrite source values.
Step 1.3 Write the tier rules BEFORE classifying
Write docs/tier_rules.md first. Suggested rules (adjust to what your file actually contains, then freeze them):
Tier 1 (exact identity). The cleaned CAS number maps to exactly one DTXSID, the DSSTox record is a single defined chemical (not a mixture, UVCB, polymer or extract), and the source name and DSSTox preferred name agree or differ only by a documented synonym.
Tier 2 (provisionally supported). The match rests on a synonym or alias, or the CAS maps to more than one DTXSID but name and structure information narrow it to one candidate that still needs confirmation.
Tier 3 (unresolved or complex). Mixtures, complex materials (oils, extracts, fatty-acid blends, gums), polymers, records with no valid CAS, or CAS numbers that map to several plausible DSSTox substances.
Write specific rules for salts (a salt and its parent acid are different DTXSIDs and are not merged), isomers and hydrates. Never merge two DTXSIDs because their names look similar (Sec. 2.2).
If your file has a DSSTox substance-type column, use it for the mixture and UVCB screen. VERIFY the exact labels.
Step 1.4 Classify
Run scripts/02_tier_chemicals.py to add tier and tier_evidence (a short text field: which rule fired and what you compared). Be careful with the rows that are not obvious. Hand-review all Tier 2 candidates and any Tier 1 chemical whose name looks like a salt, mixture or group.
Step 1.5 Consolidate duplicates
Group by DTXSID. Several FDA source records can point to one DTXSID. Collapse them into one master chemical row.
Keep the traceability file data/processed/source_to_master_crosswalk.csv with columns source_database, source_record_id, source_name, cas_original, cas_clean, dtxsid, tier, tier_evidence.
Check: master['dtxsid'].is_unique must be true for Tier 1.
Step 1.6 Outputs and commit
data/processed/chemicals_tier1.csv (one row per Tier 1 chemical)
data/processed/source_to_master_crosswalk.csv
results/funnel_stage1.csv: source records, unique CAS, valid CAS, DTXSID matched, Tier 1, Tier 2, Tier 3, and counts of Tier 2 and 3 by reason
Spot check: pick 30 random Tier 1 chemicals and look each one up on the EPA CompTox Chemicals Dashboard (search by DTXSID). Confirm the name and CAS agree. Record the result in results/tier1_spotcheck.csv.
Write a decision log entry. FREEZE: commit and run git tag tier1_v1.

Part 2. ToxCast data and assay eligibility (Sec. 2.3, 2.4, 4.1, 4.2) (Days 1 to 5)
Step 2.1 Choose and download the release
Go to the EPA page titled Exploring ToxCast Data (under CompTox Tools > Toxicity Forecasting (ToxCast)). When I checked, EPA stated that the most recent release was invitrodb v4.3, released August 2025, and that earlier releases remain available. Check the page again on the day you download in case a newer release exists.
Pick one release and use it for the whole project. Do not mix releases.
The release package contains a MySQL database, release notes, summary files, assay descriptions and concentration-response plots.
Choose your route:
Route A (recommended for 10 days): summary files. Download the summary CSV package and the assay annotation files. No database server needed. Loads straight into pandas.
Route B: MySQL database plus the tcpl R package. More complete (all tables, flags, raw curve information) but needs MySQL setup and several extra days. Use only if Route A lacks a field you need.
Download the release notes and the README that ship with the files. They define activity calls, flags and field names, and you will cite them.
Add the rows to docs/data_versions.csv with the checksum before you unzip anything. Do not assume the filename tells you the release (Sec. 2.3). Confirm the version inside the README or release notes.
Put everything in data/raw/toxcast/.
Step 2.2 Read the documentation and list your fields
Before coding, read the release notes and README and write docs/toxcast_fields.md. You need to identify, in the files you actually have:
What you need
What to look for (VERIFY exact names)
Chemical ID
DTXSID (sometimes labelled dsstox_substance_id)
Assay endpoint ID and name
an endpoint ID (aeid) and endpoint name (aenm)
Sample ID
spid (one chemical can have several samples)
Active call
hitc (hit call) and the documented threshold for a positive
Potency
ac50, model name
Flags
quality-control flag fields and their meanings
Assay source and design type
source name (for example NVS, ATG, TOX21) and technology or design type
Intended target
target name, target family, species
Gene ID
NCBI (Entrez) Gene ID of the intended target
Cytotoxicity
any cytotoxicity burst or cytotoxicity lower-bound fields (see Part 3)

For each item, write the file name, column name and EPA's definition. If a field does not exist in your release, write that down as well. It affects Part 3.
Active call threshold. In recent releases the hit call is a continuous value, and EPA documents a cutoff for calling a result active. VERIFY the cutoff in the release notes and copy it into docs/toxcast_fields.md with the page reference. Do not use your own threshold.
Step 2.3 Load and filter to Tier 1 chemicals
Run scripts/03_load_toxcast.py:
Read the result summary file(s) into pandas with dtype=str first, then convert numeric columns deliberately.
Keep only rows whose DTXSID is in chemicals_tier1.csv.
Save data/interim/toxcast_tier1_raw.parquet.
Record in results/funnel_stage2a.csv: Tier 1 chemicals present in ToxCast versus absent. Absent chemicals are not inactive. They are not measured (Sec. 3).
Step 2.4 Build the assay annotation table
Run scripts/04_assay_annotation.py to produce one row per assay endpoint with: aeid, assay_endpoint_name, assay_source, design_type, intended_target_name, target_family, target_species, ncbi_gene_id, measurement_description.
Cleaning rules:
Convert gene IDs to integers stored as strings. Drop blank, NA and non-numeric values into an unmapped list instead of deleting them silently.
Where one endpoint lists several genes, keep one row per endpoint and gene, and flag multi_gene = True. Multi-gene endpoints are Category B or C (Part 2, Step 2.5).
Keep only human target species for the primary analysis. Rat, mouse or other species targets go on the excluded list with the reason non_human_target. Do not guess orthologs (Sec. 4.1).
Step 2.5 Classify every assay as Category A, B or C
Write docs/assay_eligibility_rules.md first, then code it in scripts/05_assay_eligibility.py. Suggested decision rules:
Category A (gene-specific). One intended target, a verified human NCBI Gene ID, and a measurement that reads that one target (biochemical binding, enzyme activity, single-receptor reporter or transactivation).
Category B (pathway or target-family). Multi-gene signalling readouts, pathway reporters, family-level targets, or any case where the readout is downstream of the named target.
Category C (nonspecific or ambiguous). Viability, cytotoxicity, cell-cycle, morphology, mitochondrial membrane potential, general stress, or unresolved mapping.
For each assay record: category, category_reason (one line), reviewed_by. Viability and cytotoxicity assays go into a separate list used only for quality control (Sec. 4.1).
Also write the second eligibility requirement (Sec. 4.1): the measurement must be well enough characterized to define a compatible CTD category. You can only finish this after Part 5 Step 5.2, but record a provisional flag compat_candidate now.
Step 2.6 Define assay families (Sec. 4.4)
Write docs/assay_families.md. A simple, defensible rule: family = assay source plus design type (for example a biochemical binding panel is one family, a cell-based reporter panel from one platform is another, a multiplexed gene-expression platform is another). Assign every Category A assay to exactly one family using documented columns only, not outcomes.
Step 2.7 FREEZE the assay eligibility table
Save data/processed/assay_eligibility_v1.csv (assay, category, reason, family, gene ID, species). This must be done before you have looked at any CTD result for these chemicals. Write the decision log entry and run git tag assay_elig_v1.
Step 2.8 Collapse replicates to the endpoint level (Sec. 2.3)
Run scripts/06_toxcast_endpoint_states.py:
Join Tier 1 chemicals to eligible Category A assays on DTXSID and endpoint ID.
One chemical can have several sample IDs for the same endpoint. Collapse to one row per chemical per endpoint using a rule you write down first. Suggested rule: active if at least half of the evaluable samples are active, inactive if none are, otherwise inconclusive. Record n_samples.
Replicates are not independent confirmation, so never count samples as separate endpoints.
Step 2.9 Code the activity state (Sec. 4.2)
Create activity_state with exactly these values:
State
Meaning
active
meets the documented active call and has no disqualifying flag
inactive_evaluable
documented inactive call with adequate data
inconclusive
ambiguous call, borderline fit, or conflicting samples
unavailable
no usable result for that chemical and endpoint
qc_excluded
result removed for documented quality-control or annotation reasons

A missing value is never coded as inactive. Do not use the mere presence of an AC50 as proof of a reliable result (Sec. 4.2).
Save data/processed/toxcast_endpoint_states_v1.csv. Check: counts by state, no endpoint with two states per chemical, row count equals unique chemical-endpoint pairs.
Step 2.10 Assay inventory report
Save results/assay_inventory.csv: endpoints per chemical, per gene and per family, plus the number of Tier 1 chemicals that have at least one eligible Category A assay (this is your second funnel stage, Sec. 3). Commit all of Part 2 and write the decision log entries.

Part 3. Cytotoxicity handling (Sec. 4.3) (Days 4 to 5)
Step 3.1 Find out what your release provides
In the release notes, README and tcpl documentation, look for chemical-specific cytotoxicity burst information (for example a cytotoxicity point estimate per chemical and the lower bound of the burst region), and how EPA says to use it. VERIFY the field names and file in your release. Do not assume a particular file exists.
Write docs/cytotox_crosswalk.md: which file and fields hold the burst estimate, the unit (concentration units), how it links to a chemical and to assay results, and EPA's documented interpretation.

Step 3.2 Decide and record (this is a gate)
Choose before you look at CTD association results:
Option 1: cytotoxicity-informed. The fields exist and link reliably to chemical-assay results. Classify each active result as not_near_burst, in_or_above_burst_region, inconclusive_cytotox or cytotox_unavailable. Only not_near_burst counts as strict gene-specific activity in the primary analysis. The burst estimate is a screening reference, not a hard biological boundary (Sec. 4.3).
Option 2: unfiltered. The fields are missing or cannot be linked. Then the primary measure is called unfiltered with respect to cytotoxicity everywhere (abstract, results, limitations). You may not claim cytotoxicity filtering.
A result with unavailable cytotoxicity information is flagged, not assumed to be clean.
Step 3.3 Implement
If Option 1: compare each active result's AC50 (same concentration units) to the chemical's burst reference, following EPA's documented rule, and store cytotox_class. Keep the original activity calls untouched in their own columns. Save data/processed/toxcast_endpoint_states_cytotox_v1.csv.
Record the decision in the decision log. FREEZE: git tag cytotox_v1.

Part 4. CTD data (Sec. 2.5) (Days 1 to 3)
Step 4.1 Download
Go to ctdbase.org/downloads. Under the chemical–gene interactions data, download CTD_chem_gene_ixns.tsv.gz (a CSV version also exists). Also download the chemicals vocabulary file (CTD_chemicals.tsv.gz) and the genes file (CTD_genes.tsv.gz). The downloads page lists file sizes and a short data dictionary for each file.
CTD releases roughly once or twice a month with no fixed cadence. Record the download date and checksum in docs/data_versions.csv. Write down the CTD release label shown on the site when you downloaded. Use this one file throughout.
Put the files in data/raw/ctd/.
Step 4.2 Read it correctly
The file begins with comment lines starting with #, including a field list. Read it like this:
import pandas as pd
cols = ['ChemicalName','ChemicalID','CasRN','GeneSymbol','GeneID','GeneForms',
        'Organism','OrganismID','Interaction','InteractionActions','PubMedIDs']
ctd = pd.read_csv('data/raw/ctd/CTD_chem_gene_ixns.tsv.gz', sep='\t',
                  comment='#', names=cols, dtype=str)
print(ctd.shape, ctd['Organism'].value_counts().head())
VERIFY the column order against the # Fields: line in the file header you downloaded.
Step 4.3 Filter and standardize
Keep human rows: OrganismID == '9606' (Homo sapiens). Save the number removed.
Drop rows with missing gene ID or chemical ID into a ctd_dropped.csv audit file with the reason.
Convert GeneID to string integers, matching the format used in the assay table.
Explode the actions. InteractionActions holds one or more entries separated by |, each in the form action-and-type joined by ^ (for example an action word such as increases, decreases or affects, then a type such as expression, activity or binding). Split on |, then split each part on ^ into ctd_action and ctd_type. VERIFY by printing all unique values of ctd_action and ctd_type and saving them to docs/ctd_action_vocabulary.csv. Use only values that actually appear in your release, and read CTD's own definitions for each (Sec. 5.1).
Keep GeneForms (it says, for example, whether an expression record refers to mRNA or protein).
Count unique PubMed IDs per chemical-gene-type. Reference counts are descriptive only and never create extra observations (Sec. 5.3).
Save data/processed/ctd_human_ixns_v1.parquet (or CSV if small enough) and results/funnel_ctd.csv.
Step 4.4 Link CTD chemicals to your DSSTox chemicals (Sec. 2.5)
Run scripts/08_chemical_crosswalk.py:
Primary link: CAS number. Join chemicals_tier1.cas_clean to CTD's CasRN (cleaned with the same function as Step 1.2).
Check every match. Compare your DSSTox preferred name to the CTD chemical name. Where they disagree, flag the row for manual review. Names alone are never enough (Sec. 2.5).
Where CAS fails, you may use CTD's synonym field as supporting evidence only, and only with a manual check.
Save data/processed/dsstox_ctd_chem_crosswalk.csv: dtxsid, cas_clean, ctd_chemical_id, ctd_chemical_name, match_basis, name_agreement (yes/no/review), decision (accepted/excluded/ambiguous), evidence.
Excluded or ambiguous chemicals go to results/ctd_unmatched_chemicals.csv and are reported, not dropped silently.
Important: a chemical with no CTD match at all is different from a matched chemical with no record for a given gene. Keep a column so you can tell them apart. (A chemical you could not match to CTD should usually be excluded from the primary comparison, because you cannot say whether CTD has curated it.)
Commit this part and write the decision log entry.

Part 5. Compatibility crosswalk (Sec. 5.1, 5.2, 5.4) (Days 3 to 4)
This is the most important scientific step and the one judges will ask about. The entrant should write and be able to defend every decision.
Step 5.1 Choose your relationship categories
To keep the study feasible and to avoid claiming effect directions that the assays cannot support (Sec. 5.3), define direction-agnostic relationship categories. A suggested set of three:
Relationship category
ToxCast side
CTD side (use real values from your vocabulary file)
Binding
biochemical receptor or ligand binding assays
any record with type binding
Activity
enzyme, transporter or receptor functional assays
any record with type activity
Expression
assays that measure transcript or protein level of the target
any record with type expression

The action word (increases, decreases, affects) is stored but not used to match, because a positive ToxCast call does not tell you the direction unless the assay says so.
Step 5.2 Fill in the compatibility table assay class by assay class
Write docs/compatibility_rationale.md with one row for every Category A assay class (Sec. 5.1):
assay_class | what it actually measures | target gene | candidate CTD category | decision | rationale | reviewer 1 | reviewer 2
Decisions use exactly three labels (Sec. 5.2):
Primary compatible: the assay measurement and CTD category are sufficiently comparable, with a written scientific reason.
Related but not strictly compatible: shared biological context but not the same relationship. Goes to secondary analysis only.
Incompatible or indeterminate: left out of the primary analysis.
Examples of judgment calls you must make and record yourself (do not copy my wording; use your own reading of assay and CTD documentation):
A biochemical binding assay versus a CTD binding record: likely primary compatible, subject to review.
A single-receptor cell-based reporter versus CTD activity or expression: could be related rather than primary, because the reporter measures downstream transcription of a construct, not the endogenous gene. Decide and justify.
A pathway reporter covering many genes: not automatically eligible; Category B.
Any assay with no defensible CTD counterpart: kept for descriptive ToxCast tables only.
Have the second person independently label the same table without seeing the first person's labels. Log disagreements in docs/compatibility_rationale.md and resolve them using assay and CTD documentation (Sec. 5.2).
Step 5.3 Write the matching rules as code
In scripts/09_compatibility_and_outcome.py, create a function ctd_category(ctd_type) that returns Binding, Activity, Expression, or None from the vocabulary actually present in your CTD file. Write unit tests in tests/ with at least five hand-made examples.
Implement the three compatibility levels (Sec. 5.4):
Strict: same chemical, same human gene, and a CTD record whose type maps to the same relationship category as the ToxCast assay class. Only strict matches give Y = 1 in the primary analysis.
Related: same chemical and gene, CTD record in a broader or indirect category. Saved for sensitivity analysis, never counted as primary positives.
Identifier-only: chemical and gene match but no defensible biological relationship. Documented, not used as a positive.
Step 5.4 Code the outcome Y
For each chemical-gene-category combination that appears in the eligible ToxCast data:
ctd_Y = 1 if at least one qualifying human CTD record of the same category exists for that chemical and gene.
ctd_Y = 0 otherwise, and set zero_type:
identifier_match_only if CTD has some human record for that chemical and gene but none in the category,
no_ctd_gene_record if CTD has no human record for that chemical-gene pair at all,
(chemicals unmatched to CTD were already excluded in Step 4.4).
Multiple PubMed references never create multiple rows (Sec. 5.3).
Step 5.5 FREEZE the crosswalk
Save data/processed/compatibility_crosswalk_v1.csv. Complete the decision log. Run git tag crosswalk_v1. After this point, do not change a compatibility decision because of what a result looks like. If you must change one, log why, when, and whether you had seen association results.
Step 5.6 Count-only strict-match check (no association testing)
Before building the full dataset, count only: how many chemical-gene-category observations exist, and how many are strict, related and identifier-only. Save results/compatibility_counts.csv. If the number of strict observations is tiny, plan now for the descriptive evidence-coverage version (Sec. 5.4, Sec. 11).

