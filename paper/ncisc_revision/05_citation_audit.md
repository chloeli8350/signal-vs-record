# Citation audit: "Do High-Throughput Screening Hits Agree With Curated Literature?"

Audited file: `paper/ncisc_revision/input/draft_original.md` (reference list at lines 353-389; body citations lines 1-349).
Compared with: `paper/references.bib` (19 entries).
Audit date: 2026-12-01. Auditor: citation agent. Nothing was invented or filled in from memory as if verified; anything not checked against a source is labelled as such.

## 0. How verification was done, and what could not be reached

| Route | Result |
|---|---|
| NCBI E-utilities (esearch by DOI `[AID]`, esummary, efetch abstracts, PMC full text) | Worked. This is the primary verification source for 14 of 19 entries. A PubMed record that carries the DOI in its article IDs confirms that the DOI points to that paper. |
| Crossref REST API (`api.crossref.org`) | **Blocked: proxy returned 403.** Not worked around. |
| `doi.org`, OpenAlex, DataCite, `pubmed.ncbi.nlm.nih.gov` | **Blocked: 403 from the proxy.** I therefore could NOT confirm by direct DOI resolution that any DOI redirects to the paper. |
| WebFetch (`jstatsoft.org`, `doi.org`, `hfpappexternal.fda.gov`, `ncbi.nlm.nih.gov`) | Failed with DNS errors (hosts outside the session's allowed network domains). I stopped trying further sites, as instructed. |
| WebSearch (reference metadata only) | Worked. It gave secondary support only (search-result summaries), and I label it as such. |

Only titles, DOIs and author names were sent to external services.
To reach Crossref, doi.org, jstatsoft.org, FDA and the NCBI Bookshelf web pages directly, those hosts would have to be allowed in the session network settings. That would turn the "secondary only" items below into primary checks.

## 1. Summary counts (19 reference-list entries)

| Category | Count | Entries |
|---|---|---|
| VERIFIED, no corrections (PubMed primary) | 9 | Arowolo & Suvorov 2024; Grulke 2019; Hu 2015; Karmaus 2016; Karmaus 2017; Kosnik et al. 2019; Kosnik & Reif 2019; Maglott 2011; Oki & Edwards 2016 |
| VERIFIED, secondary source only | 1 | Bates et al. 2015 (lme4): not in PubMed; confirmed only via web-search results (title, 4 authors, JSS 67(1) 1-48, DOI) |
| VERIFIED WITH CORRECTIONS | 5 | Davis 2025; Davis 2026; Doktorova 2020; Filer 2017; Richard 2016 |
| COULD NOT VERIFY (primary source unreachable) | 4 | U.S. EPA 2025 (partial secondary support); U.S. FDA 2026 (partial secondary support); NCBI 2010 (NLM citation form confirmed via search); R Core Team 2024 (not checked) |
| DOES NOT MATCH | 0 | None. No wrong-first-author, wrong-journal, or non-existent paper found |
| Flagged problems (see Section 5) | 6 | 3 reference entries never cited in the text (NCBI, R, FDA); Arowolo claim only partly supported; "first benchmark" wording vs Kosnik 2019; invitrodb date inconsistency (Aug 2024 vs Aug 2025); R version vs `renv.lock`; no citation for several methods |

Items the task flagged as suspicious:
- **Davis et al. 2026, "Update 2027", DOI 10.1093/nar/gkag1041.** It is real and indexed in PubMed (PMID 42922360). It is an ahead-of-print record, dated 2026 Oct 23, received 2 Sep, accepted 1 Oct 2026. It has no volume or pages yet. See row 4.
- **EPA invitrodb DOI.** This one is only partly verifiable. See row 18.
- **FDA EAFUS URL.** Also only partly verifiable. See row 19.

## 2. In-text citation inventory and cross-check

The abstract contains no citations. Every author-year citation in the body (lines 1-349) is listed below.

| # | Where (section; draft line) | Citation as written | Claim it is meant to support | Reference entry present? |
|---|---|---|---|---|
| A | 1.1 para 1; l.23 | (Richard et al., 2016; Filer et al., 2017) | ToxCast uses high-throughput in vitro assays to characterize chemical interactions with biological targets | Yes, both |
| B | 1.1 para 1; l.23 | (Davis et al., 2025, 2026) | CTD provides curated chemical-gene interaction records extracted from the published literature | Yes, both (2 entries, same first author, different author lists) |
| C | 1.1 para 2; l.25 | (Karmaus et al., 2016) | Many food chemicals have had limited toxicological evaluation | Yes |
| D | 1.1 para 2; l.25 | (Arowolo and Suvorov, 2024) | Research attention is highly concentrated: a small set of well-studied genes accounts for a large share of chemical-gene literature | Yes |
| E | 1.1 para 3; l.27 | Hu et al. (2015) | Related ToxCast chemicals to CTD disease annotations | Yes |
| F | 1.1 para 3; l.27 | Oki and Edwards (2016) | Mined ToxCast assay targets against CTD disease data | Yes |
| G | 1.1 para 3; l.27 | Kosnik et al. (2019) | Integrated Tox21/ToxCast with CTD; overlap and coverage for 3,237 shared chemicals and 285 genes | Yes |
| H | 1.1 para 3; l.27 | Kosnik and Reif (2019) | Downstream risk application built on such integrations | Yes |
| I | 1.1 para 3; l.27 | Doktorova et al. (2020) | Downstream pathway-hypothesis application built on such integrations | Yes |
| J | 1.1 para 3; l.27 | Karmaus et al. (2016, 2017) | Identified and curated food-relevant chemicals in ToxCast | Yes, both |
| K | 2.1; l.53 | (Grulke et al., 2019) | EPA DSSTox identifiers via the FDAFOODSUBS list export | Yes |
| L | 2.1; l.53 | (MC5-6; U.S. EPA, 2025) | ToxCast invitrodb v4.3 multiple-concentration activity calls | Yes |
| M | 2.1; l.53 | (... Davis et al., 2025, 2026) | Curated human chemical-gene interactions from a single dated CTD release | Yes |
| N | 2.7; l.99 | (lme4; Bates et al., 2015) | Logistic models with chemical and gene random intercepts | Yes |
| O | 2.8; l.103 | (NCBI gene2pubmed; Maglott et al., 2011) | Gene-linked PubMed counts | Yes |

### 2a. Reference entries never cited in the body text

| Entry | Evidence |
|---|---|
| **NCBI 2010 (Entrez Programming Utilities Help)** | The body says "retrieved via NCBI E-utilities on 27 November 2026" (l.103) with **no author-year citation**. Needs an in-text "(National Center for Biotechnology Information, 2010)" or deletion. |
| **R Core Team 2024** | No in-text citation. R appears only as "Python and R" (l.337) and "a different R installation" (l.89). Add a citation at the first model use (l.99) or delete. |
| **U.S. FDA 2026 (Substances Added to Food)** | No in-text citation. The text says "three U.S. FDA inventories --- Substances Added to Food (formerly EAFUS), the SCOGS inventory, and the Color Additives inventory" (l.53) with no author-year. Only one of the three inventories has a reference entry (none for SCOGS or Color Additives). |

### 2b. Citations without a reference entry
None. All 15 in-text citation groups map to an entry. The specific forms you asked about:
- "Davis et al., 2025, 2026": two entries exist (2025: 10 authors; 2026: 9 authors). Both collapse to "Davis et al." under 4-plus-author rules, so "2025, 2026" is acceptable.
- "Karmaus et al., 2016, 2017": two entries exist, with different co-author sets but the same first author. Acceptable.
- "Richard et al., 2016; Filer et al., 2017": two separate entries. Correct as written.
- "Kosnik et al. 2019" and "Kosnik and Reif 2019": two different 2019 papers with the same first author. No a/b suffix is needed because the in-text forms differ (et al. vs and Reif), but a bare "Kosnik 2019" would be ambiguous.
- "Maglott et al., 2011": matches the entry.

### 2c. Year/author-list mismatches between citation and entry
None between the text and the list. The mismatches that exist are between the list and the true records (Section 3).

### 2d. Style inconsistencies
- Parenthetical citations use a comma ("Karmaus et al., 2016"). That is APA-like, while the reference list is Chicago author-date. Chicago omits the comma ("Karmaus et al. 2016"). Decide on one convention. I have not changed the body text.
- The Richard et al. entry gives three authors then "et al." Chicago 17th ed. lists the first seven authors for sources with more than ten authors. This paper has 18 authors.
- Journal-neutral list order is correct (alphabetical; Kosnik et al. before Kosnik and Reif by second author).

## 3. Per-reference verification table

Status key: V = VERIFIED; VC = VERIFIED WITH CORRECTIONS; CNV = COULD NOT VERIFY.
"Source" is the record the check relied on. All PubMed checks (esummary/efetch) were run 2026-12-01.

| # | Reference (as in draft) | Source (PMID) | First / last author actually returned | Journal, year, vol(issue), pages | DOI maps to this paper? | Status | Exact corrections / notes |
|---|---|---|---|---|---|---|---|
| 1 | Arowolo & Suvorov 2024, "Underexplored Molecular Mechanisms of Toxicity" | PubMed 39051348; PMC 11270369 | Arowolo O / Suvorov A (2 authors) | J Xenobiot 2024 Jul 18; 14(3): 939-949 | Yes: DOI in PubMed article IDs | **V** | None. |
| 2 | Bates, Mächler, Bolker, Walker 2015, lme4 | Not in PubMed. Web search only. | Bates / Walker (4 authors) per search summary | J Stat Softw 67(1): 1-48 | DOI 10.18637/jss.v067.i01 appears in the search result | **V (secondary only)** | Search summary notes the date differs across repositories (ETH 2015-10-07; one profile gives 2020). The 2015 volume year is not in doubt. Re-check at jstatsoft.org when the host is allowed. |
| 3 | Davis et al. 2025, CTD 20th anniversary | PubMed 39385618 | Davis AP / Mattingly CJ (10 authors) | Nucleic Acids Res 2025 Jan 6; 53(D1): D1328-D1334 | Yes | **VC** | Author list matches (10 authors, Strong included). Fix initial: "C. Mattingly" should be "C. J. Mattingly". |
| 4 | Davis et al. 2026, CTD "Update 2027" | PubMed 42922360 (status: ahead of print) | Davis AP / Mattingly CJ (9 authors; Strong absent) | Nucleic Acids Res, epub 2026 Oct 23; no volume/pages yet (pii gkag1041); received 2026-09-02, accepted 2026-10-01 | Yes | **VC** | Title, author list (9, no Strong) and DOI all match. Corrections: "C. Mattingly" to "C. J. Mattingly"; mark as "Advance online publication, 23 October 2026" (as the .bib note already does; the draft list omits it). Not suspicious: the "Update 2027" title is the biennial naming convention and the record is real. Add volume and pages when assigned. |
| 5 | Doktorova et al. 2020 | PubMed 32251711 | Doktorova TY / Hardy B (5 authors; Oki, Mohorič, Exner in between) | Regul Toxicol Pharmacol 2020 Jul; 114: 104652 | Yes | **VC** | Title is truncated in the draft. Full title: "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation: The Use Case of Non-Genotoxic Induced Hepatocellular Carcinoma." (the .bib has it right). |
| 6 | Filer et al. 2017, tcpl | PubMed 27797781 | Filer DL / Martin MT (5 authors) | Bioinformatics 2017 Feb 15; 33(4): 618-620 | Yes | **VC (cosmetic)** | The package name is lower-case: "tcpl: The ToxCast Pipeline for High-Throughput Screening Data." The draft's "Tcpl" is a capitalisation artefact. |
| 7 | Grulke et al. 2019, DSSTox | PubMed 33426407 | Grulke CM / Richard AM (4 authors) | Comput Toxicol 2019 Nov 1; 12 (article 100096) | Yes | **V** | Note: PubMed spells the third author "Thillanadarajah I" here but "Thillainadarajah I" in Richard 2016. The draft follows the Grulke record; leave as is. |
| 8 | Hu et al. 2015 | PubMed 26505644 | Hu B / Johnson T (5 authors) | Chem Res Toxicol 2015 Nov 16; 28(11): 2210-2223 | Yes | **V** | None. |
| 9 | Karmaus et al. 2016 | PubMed 27103583 | Karmaus AL / Houck KA (4 authors) | Food Chem Toxicol 2016 Jun; 92: 188-196 | Yes | **V** | None. |
| 10 | Karmaus et al. 2017 | PubMed 28285935 | Karmaus AL / Fix LA (5 authors) | Food Chem Toxicol 2017 May; 103: 174-182 | Yes | **V** | None. |
| 11 | Kosnik et al. 2019 (integration) | PubMed 31453412; PMC 6709694 | Kosnik MB / Mattingly CJ (5 authors) | Comput Toxicol 2019 Nov; 12 (article 100094) | Yes | **V** | None. |
| 12 | Kosnik & Reif 2019 (DisQGOS) | PubMed 31323264 | Kosnik MB / Reif DM (2 authors) | Toxicol Appl Pharmacol 2019 Sep 15; 379: 114674 | Yes | **V** | None. |
| 13 | Maglott et al. 2011, Entrez Gene | PubMed 21115458 | Maglott D / Tatusova T (4 authors) | Nucleic Acids Res 2011 Jan; 39 (Database issue): D52-D57 | Yes | **V** | None. The draft's "39(suppl_1)" is the Oxford-style label for the Database issue: fine. |
| 14 | NCBI 2010, Entrez Programming Utilities Help | Web search only | Corporate author: NCBI | NLM form: "Entrez Programming Utilities Help [Internet]. Bethesda (MD): National Center for Biotechnology Information (US); 2010-" | n/a (book URL NBK25501 appeared in results) | **CNV** (primary page unreachable) | The 2010- start date and publisher form are consistent with the draft. Search shows chapters authored by E. Sayers, but the whole-book editor was not confirmed. Not cited in the text (Section 2a). |
| 15 | Oki & Edwards 2016 | PubMed 27108252 | Oki NO / Edwards SW (2 authors) | Toxicology 2016 Mar 28; 350-352: 49-61 | Yes | **V** | None. |
| 16 | R Core Team 2024 | Not checked | n/a | n/a | n/a | **CNV** | No web check was run. Year must match the R version actually used: `renv.lock` records R 4.6.1, `docs/decision_log.md` says R 4.3.3 here and 4.4 for step 14, and `docs/STATISTICAL_REVIEW_PACKET.md` mentions 4.3.3. A single "2024" cannot be right for all of these. Not cited in the text. |
| 17 | Richard et al. 2016 | PubMed 27367298 | Richard AM / Thomas RS (18 authors) | Chem Res Toxicol 2016 Aug 15; 29(8): 1225-1251 | Yes | **VC** | Metadata correct. Author list should read "Richard, A. M., R. S. Judson, K. A. Houck, C. M. Grulke, P. Volarath, I. Thillainadarajah, C. Yang, et al." (first seven, then et al.), not three then et al. |
| 18 | U.S. EPA 2025, "ToxCast Invitrodb Version 4.3", DOI 10.23645/epacomptox.6062623.v14 | Web search (secondary); repo `docs/data_versions.csv` | n/a | n/a | **Not confirmed directly.** Search shows the DOI stem 10.23645/epacomptox.6062623 is EPA's figshare record "ToxCast Database (invitroDB)" with many versions; one listing gives version 14 as 2025-09-03; EPA release of invitrodb v4.3 is August 2025 | **CNV** (partial secondary support) | (a) The version-suffixed DOI (.v14) is plausible but I could not confirm that v14 is the v4.3 release. (b) The figshare record title is "ToxCast Database (invitroDB)", not "ToxCast Invitrodb Version 4.3". (c) The `.bib` points to a different location (clowder.edap-cluster.com), the draft to the DOI: pick one. (d) `docs/data_versions.csv` records v4.3, release date 2025-08-21. See Section 5 on "Aug 2024" in Table 1. |
| 19 | U.S. FDA 2026, "Substances Added to Food (formerly EAFUS)", hfpappexternal.fda.gov URL | Web search (secondary) | n/a | n/a | n/a | **CNV** (partial secondary support) | Search confirms that FDA's "Substances Added to Food (formerly EAFUS)" inventory exists, that it replaced EAFUS in June 2018, and that the hfpappexternal.fda.gov/scripts/fdcc portal lists it. I could not open the exact `?set=FoodSubstances` URL or confirm the "last updated 2026-09-08" file-header date recorded in the `.bib`. The FDA page was not fetched. The draft's "2026" is the file-header date, not a publication date: say "last updated 8 September 2026; accessed 5 November 2026". Not cited in the text. |

## 4. Does each source support the claim it is cited for?

Basis: PubMed abstracts and, where available in PMC, full text. "Supports / partly / not checked".

| Claim (see Section 2 letter) | Source | Verdict | Basis |
|---|---|---|---|
| A. ToxCast uses HTS in vitro assays to characterize chemical interactions with targets | Richard 2016; Filer 2017 | **Supports (partly for Richard)** | Richard 2016 abstract: ToxCast "is testing a large library ... using in vitro high-throughput screening approaches". It is mainly a review of the chemical library, not of assay-target interactions. Filer 2017 abstract: tcpl pipeline for storing, normalizing and dose-response modelling of HTS data. Together they support "ToxCast uses HTS assays" but not "characterize interactions with biological targets" directly. Acceptable; a ToxCast assay-target source could be added. |
| B. CTD provides curated chemical-gene interactions extracted from the literature | Davis 2025; Davis 2026 | **Supports** | Davis 2026 abstract: "integrating expertly curated content from the scientific literature" linking chemicals, genes/proteins, phenotypes, diseases; "over 110 million integrated toxicogenomic connections". Davis 2025 not abstract-checked, but is the standard CTD update. |
| C. Many food chemicals have limited toxicological evaluation | Karmaus 2016 | **Supports** | Abstract: "Thousands of chemicals are directly added to or come in contact with food, many of which have undergone little to no toxicological evaluation." |
| D. Research attention highly concentrated; small set of well-studied genes accounts for a large share of chemical-gene literature | Arowolo & Suvorov 2024 | **Partly** | Abstract and introduction: "Social biases may concentrate the attention of researchers on a small number of well-known molecules/mechanisms leaving others underexplored", offered as a view drawn from other studies. The paper's own data are CTD chemical-gene interaction counts (17,338 genes) against per-gene publication counts (19,243 genes) to find 1,110 underexplored, chemically sensitive genes. Full text (PMC) has no "large share of chemical-gene literature" figure. It supports "attention is concentrated and many chemically sensitive genes are understudied", not the quantified "large share". Suggest rewording to match, or adding a source that quantifies concentration (see Section 6). |
| E. Hu 2015 related ToxCast chemicals to CTD disease annotations | Hu 2015 | **Supports** | Abstract: "explored the relationships between ToxCast chemicals, their ToxCast in vitro test results, and their annotations of human disease/adverse event end points as captured in the CTD database." |
| F. Oki & Edwards 2016 mined ToxCast assay targets against CTD disease data | Oki & Edwards 2016 | **Supports** | Abstract: Frequent Itemset Mining "to find associations between the gene targets of ToxCast HTS assays and disease data from CTD by using the chemicals as the common aggregators." Note the paper is an AOP-signature study, and it also used CTD gene-expression data. |
| G. Kosnik 2019: overlap and coverage for 3,237 shared chemicals and 285 genes | Kosnik et al. 2019 | **Supports (confirmed in full text, not in abstract)** | The abstract has no numbers. PMC full text, section 2.3: "3,237 chemicals (36% of all HTS chemicals and 25% of all CTD chemicals) were shared"; "Among the 366 genes implicated in HTS assays, 285 were identified in CTD ... The 285 genes and 3,237 chemicals common to both CTD and HTS form the intersecting dataset." The later filtered intersecting set is 1,344 chemicals, so "3,237" refers to the pre-filter overlap. |
| H. Kosnik & Reif 2019: downstream risk application | Kosnik & Reif 2019 | **Supports** | Abstract: DisQGOS links Tox21/ToxCast HTS, CTD chemical-disease data, IRIS, ExpoCast and DisGeNET into a chemical-disease risk value. |
| I. Doktorova 2020: pathway-hypothesis application | Doktorova et al. 2020 | **Supports** | Abstract: "association mining methods were applied to high-throughput screening ... data present in ToxCast and Comparative Toxicogenomics Database" for AOP hypothesis generation. |
| J. Karmaus 2016, 2017: identified and curated food-relevant chemicals in ToxCast | Karmaus 2016; 2017 | **Supports** | 2016: compiled 8,659 food-relevant chemicals, 1,530 in ToxCast. 2017: manual curation of food-use annotation, 1,211 chemicals confirmed as current US food use. |
| K. DSSTox identifiers via FDAFOODSUBS export | Grulke 2019 | **Supports (background)** | Describes DSSTox. It does not describe the FDAFOODSUBS list itself, which is a dashboard list; consider adding the CompTox Dashboard paper (Section 6). |
| L. ToxCast invitrodb v4.3 MC5-6 | U.S. EPA 2025 | **Not checked** | Source not retrievable (Section 3, row 18). |
| M. CTD release 29 Oct 2026 | Davis 2025, 2026 | **Supports the resource, not the release** | Neither paper can describe a 29 Oct 2026 data release (Davis 2026 was accepted 1 Oct 2026). Fine as a resource citation; cite the release date as in `docs/data_versions.csv`. |
| N. lme4 for logistic mixed models | Bates 2015 | **Partly** | The cited JSS paper covers linear mixed models; the search summary states generalized models were deferred. The same paper is the standard lme4 citation (`glmer` is covered by `citation("lme4")`), so this is conventional, not wrong. |
| O. NCBI gene2pubmed counts | Maglott 2011 | **Partly** | Abstract: Entrez Gene records include "links to citations" and are available via E-utilities and FTP. gene2pubmed is an Entrez Gene FTP file; the abstract does not name it. Plausible, not confirmed. |

Other claims in the text that deserve attention:
- **"first relationship-level benchmark" / "none of these studies" (l.15, l.27).** Kosnik 2019 compared HTS and CTD at the chemical-gene association level. Its Figure 1 legend marks "Chemical-gene associations found in both CTD and HTS" as an overlap class, and the text reports that 67% of 4,771 chemical-gene associations (in a PD case study) came from CTD versus 15.8% exclusively from HTS. It does not test whether activity predicts a same-relationship-type curated record, so the novelty claim can stand, but wording should say so explicitly, for example "the first test of whether ... " Reviewers will check this paper.

## 5. Open issues and suspicious entries

1. **Three reference entries never cited** (NCBI 2010, R Core Team 2024, FDA 2026). Cite in the text or remove them.
2. **Davis 2026 is real.** It is ahead-of-print, and the PubMed record was created two days after the cited online date. No action beyond adding "Advance online publication" and updating volume/pages if assigned before submission.
3. **EPA invitrodb reference is only weakly verified.** Open questions: is `.v14` the v4.3 release, and is the title right? Direct check needed at epa.figshare.com or Crossref/DataCite.
4. **Date inconsistency for invitrodb.** Table 1 row says "(MC5-6, Aug 2024)". `docs/data_versions.csv` records invitrodb v4.3 released 2025-08-21 and a data file named `mc5-6_winning_model_fits-flags_invitrodbv4_3_AUG2024.csv`. The "Aug 2024" is probably copied from that file name. EPA's naming and the actual release date disagree, so write "invitrodb v4.3, August 2025 release". This is a fact-check item for the authors, not a citation error.
5. **R version and year.** `renv.lock` says R 4.6.1; `docs/decision_log.md` says R 4.3.3 here and 4.4 for step 14. Fix the year in the R entry to match the version actually used, and state the version in the text.
6. **FDA entry.** The year (2026) is a file-header date, not a publication year, and the exact URL could not be opened. Reword as an accessed-date entry. SCOGS and Color Additives inventories have no entries.
7. **Arowolo & Suvorov overstated** (claim D). Reword or add a quantifying source.
8. **Methods without any citation:** Cohen's kappa; Benjamini-Hochberg; permutation tests; chemical-clustered bootstrap; grouped cross-validation and AUC; ToxCast cytotoxicity-burst filtering; EPA CompTox Dashboard and PubChem lookups; MeSH. See Section 6.
9. **Style:** comma in parenthetical citations (APA-like) versus Chicago reference list; Richard et al. author list truncation.
10. **Sources I could not reach directly:** Crossref, doi.org, jstatsoft.org, FDA portal, NCBI Bookshelf page. Allowing those hosts would let the secondary-only and CNV entries be upgraded.

## 6. Additional citations the paper obviously needs (SUGGESTIONS ONLY)

Status shown is what I actually checked. "Metadata verified" means the PubMed record exists and matches the details shown; it does not mean I read the paper or checked what it says.

| Need (where) | Suggested source | Status |
|---|---|---|
| ToxCast cytotoxicity-burst filtering (2.3, l.65) | Judson, R., et al. 2016. "Analysis of the Effects of Cell Stress and Cytotoxicity on In Vitro Assay Activity Across a Diverse Chemical and Assay Space." Toxicological Sciences 152(2): 323-339. doi:10.1093/toxsci/kfw092 | Metadata verified (PubMed 27208079; 21 authors, Judson R ... Thomas RS). A second record, PMID 27605417 (Toxicol Sci 153(2): 409, doi 10.1093/toxsci/kfw148), is a separate published item, apparently a correction notice; do not cite it. Content support not checked. |
| Cohen's kappa (2.3, 2.4, 2.7, 3.2) | Cohen, J. 1960. "A Coefficient of Agreement for Nominal Scales." Educational and Psychological Measurement 20(1): 37-46. | **UNVERIFIED: written from memory; not in PubMed, no access.** |
| Interpretation of kappa magnitude ("moderate" for 0.49) (4.4) | Landis, J. R., and G. G. Koch. 1977. "The Measurement of Observer Agreement for Categorical Data." Biometrics 33(1): 159-174. | Metadata verified (PubMed 843571). Content not checked. |
| Benjamini-Hochberg (2.6(v), 3.2) | Benjamini, Y., and Y. Hochberg. 1995. "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing." Journal of the Royal Statistical Society: Series B 57(1): 289-300. | **UNVERIFIED: written from memory; not in PubMed, no access.** |
| Bootstrap | Efron, B., and R. J. Tibshirani. 1993. *An Introduction to the Bootstrap.* Chapman & Hall. | **UNVERIFIED: from memory.** A cluster-bootstrap reference (e.g. Field and Welsh 2007, J. R. Stat. Soc. B) may suit better; not verified. |
| Permutation tests | A standard permutation-test text (e.g. Good 2005). | **UNVERIFIED: not searched.** |
| AUC / ROC (2.8, 3.4) | A standard ROC reference such as Hanley and McNeil 1982 (Radiology). | **UNVERIFIED: PubMed title search returned no hit; not confirmed.** |
| EPA CompTox Chemicals Dashboard (2.2, 2.1) | Williams, A. J., et al. 2017. "The CompTox Chemistry Dashboard: A Community Data Resource for Environmental Chemistry." Journal of Cheminformatics 9(1): 61. doi:10.1186/s13321-017-0247-6 | Metadata verified (PubMed 29185060; Williams AJ ... Richard AM, 11 authors). Content not checked. |
| Concentration of research attention (1.1, claim D) | Stoeger, T., et al. 2018. "Large-scale investigation of the reasons why potentially important genes are ignored." PLoS Biology 16(9): e2006643. doi:10.1371/journal.pbio.2006643. Haynes, W. A., et al. 2018. "Gene annotation bias impedes biomedical research." Scientific Reports 8(1): 1362. doi:10.1038/s41598-018-19333-x | Metadata verified for both (PubMed 30226837 and 29358745). Content support not checked. |
| NCBI E-utilities (2.8) | A recent NCBI database-resources paper (e.g. Sayers et al. 2022, Nucleic Acids Res 50(D1): D20-D26, doi:10.1093/nar/gkab1112) in addition to, or instead of, the Bookshelf entry. | Metadata verified (PubMed 34850941; 25 authors, Sayers EW ... Sherry ST). It is a general NCBI-resources paper, so check whether it suits as the E-utilities citation. |
| PubChem lookups (2.2) | A PubChem database paper. | **UNVERIFIED: not searched.** |

## 7. Proposed corrected reference list (Chicago author-date, DOI links)

Corrections are applied only where verified in Section 3. Entries that could not be verified carry a flag. Items that are only cosmetic corrections (title case for "tcpl") are applied because the journal's own title confirms them.

Arowolo, O., and A. Suvorov. 2024. "Underexplored Molecular Mechanisms of Toxicity." *Journal of Xenobiotics* 14 (3): 939-949. https://doi.org/10.3390/jox14030052.

Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. "Fitting Linear Mixed-Effects Models Using lme4." *Journal of Statistical Software* 67 (1): 1-48. https://doi.org/10.18637/jss.v067.i01. [verified from secondary sources only]

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2025. "Comparative Toxicogenomics Database's 20th Anniversary: Update 2025." *Nucleic Acids Research* 53 (D1): D1328-D1334. https://doi.org/10.1093/nar/gkae883.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2026. "Comparative Toxicogenomics Database: Update 2027." *Nucleic Acids Research*. Advance online publication, October 23, 2026. https://doi.org/10.1093/nar/gkag1041. [add volume and pages when assigned]

Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation: The Use Case of Non-Genotoxic Induced Hepatocellular Carcinoma." *Regulatory Toxicology and Pharmacology* 114: 104652. https://doi.org/10.1016/j.yrtph.2020.104652.

Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. "tcpl: The ToxCast Pipeline for High-Throughput Screening Data." *Bioinformatics* 33 (4): 618-620. https://doi.org/10.1093/bioinformatics/btw680.

Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. "EPA's DSSTox Database: History of Development of a Curated Chemistry Resource Supporting Computational Toxicology Research." *Computational Toxicology* 12: 100096. https://doi.org/10.1016/j.comtox.2019.100096.

Hu, B., E. Gifford, H. Wang, W. Bailey, and T. Johnson. 2015. "Analysis of the ToxCast Chemical-Assay Space Using the Comparative Toxicogenomics Database." *Chemical Research in Toxicology* 28 (11): 2210-2223. https://doi.org/10.1021/acs.chemrestox.5b00369.

Karmaus, A. L., D. L. Filer, M. T. Martin, and K. A. Houck. 2016. "Evaluation of Food-Relevant Chemicals in the ToxCast High-Throughput Screening Program." *Food and Chemical Toxicology* 92: 188-196. https://doi.org/10.1016/j.fct.2016.04.012.

Karmaus, A. L., T. D. Trautman, M. Krishan, D. L. Filer, and L. A. Fix. 2017. "Curation of Food-Relevant Chemicals in ToxCast." *Food and Chemical Toxicology* 103: 174-182. https://doi.org/10.1016/j.fct.2017.03.006.

Kosnik, M. B., A. Planchart, S. W. Marvel, D. M. Reif, and C. J. Mattingly. 2019. "Integration of Curated and High-Throughput Screening Data to Elucidate Environmental Influences on Disease Pathways." *Computational Toxicology* 12: 100094. https://doi.org/10.1016/j.comtox.2019.100094.

Kosnik, M. B., and D. M. Reif. 2019. "Determination of Chemical-Disease Risk Values to Prioritize Connections Between Environmental Factors, Genetic Variants, and Human Diseases." *Toxicology and Applied Pharmacology* 379: 114674. https://doi.org/10.1016/j.taap.2019.114674.

Maglott, D., J. Ostell, K. D. Pruitt, and T. Tatusova. 2011. "Entrez Gene: Gene-Centered Information at NCBI." *Nucleic Acids Research* 39 (Database issue): D52-D57. https://doi.org/10.1093/nar/gkq1237.

National Center for Biotechnology Information. 2010-. *Entrez Programming Utilities Help* [Internet]. Bethesda, MD: National Center for Biotechnology Information (US). https://www.ncbi.nlm.nih.gov/books/NBK25501/. [UNVERIFIED: NLM citation form confirmed via search only; page not opened; add accessed date, 27 November 2026; not cited in text]

Oki, N. O., and S. W. Edwards. 2016. "An Integrative Data Mining Approach to Identifying Adverse Outcome Pathway Signatures." *Toxicology* 350-352: 49-61. https://doi.org/10.1016/j.tox.2016.04.004.

R Core Team. 2024. *R: A Language and Environment for Statistical Computing.* Vienna: R Foundation for Statistical Computing. https://www.R-project.org/. [UNVERIFIED: not checked; year must match the R version actually used (renv.lock says 4.6.1; decision log says 4.3.3 / 4.4); not cited in text]

Richard, A. M., R. S. Judson, K. A. Houck, C. M. Grulke, P. Volarath, I. Thillainadarajah, C. Yang, et al. 2016. "ToxCast Chemical Landscape: Paving the Road to 21st Century Toxicology." *Chemical Research in Toxicology* 29 (8): 1225-1251. https://doi.org/10.1021/acs.chemrestox.6b00135.

U.S. Environmental Protection Agency. 2025. "ToxCast Invitrodb Version 4.3." https://doi.org/10.23645/epacomptox.6062623.v14. [UNVERIFIED: DOI and title not confirmed; figshare record title appears to be "ToxCast Database (invitroDB)"; confirm that .v14 is the v4.3 release]

U.S. Food and Drug Administration. 2026. "Substances Added to Food (Formerly EAFUS)." Last updated September 8, 2026; accessed November 5, 2026. https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=FoodSubstances. [UNVERIFIED: portal and inventory confirmed by search only; exact URL and "last updated" date not opened; not cited in text; SCOGS and Color Additives inventories have no entries]

Notes on the proposal:
- No author-year edits have been made to the body text. The three uncited entries (NCBI, R, FDA) need in-text citations added by the authors, or deletion.
- The `.bib` file already carries the full Doktorova title and the Davis 2026 "Advance online publication" note; the draft list lost both.
- The `.bib` entry for FDA records "last updated 2026-09-08; downloaded 2026-11-05"; I took those dates from the `.bib` and have not independently verified them.
