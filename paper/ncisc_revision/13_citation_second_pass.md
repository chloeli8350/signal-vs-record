# Citation second pass: reference list and citations in 06_final_paper.md

Audited: `06_final_paper.md`, reference list (lines 320-356, 19 entries) and all in-text citations (lines 28, 30, 32, 56, 90, 106).
Compared with: `05_citation_audit.md` (first pass, 2026-12-01). Date of this pass: 2026-12-02.
`11_*` files were not read. Only titles, DOIs and author names were sent to external services. No file other than this one was written; no git commit or push was run.

## 0. Routes tried and what was reachable

| Route | Result |
|---|---|
| NCBI E-utilities (PubMed esearch/esummary/efetch, PMC efetch, Books esearch/esummary) | **Worked.** Primary source for 14 of 19 entries, for NCBI 2010, for Davis 2026 status, for the Maglott full text, and for the section 4 candidates. |
| `api.crossref.org` (curl, one attempt) | **Blocked: proxy CONNECT 403.** Not worked around. |
| Europe PMC REST (`www.ebi.ac.uk`, two attempts) | **Blocked: 403.** |
| OpenAlex (`api.openalex.org`) | **Blocked: 403.** |
| `api.figshare.com`, `epa.figshare.com` (curl) | **Blocked: 403.** |
| `cran.r-project.org` (curl) | **Blocked: 403.** |
| `www.ncbi.nlm.nih.gov` Bookshelf pages and `ftp.ncbi.nlm.nih.gov` README (curl) | **Blocked: 403.** Only the E-utilities host is reachable. |
| WebFetch: `svn.r-project.org`, `epa.figshare.com`, `www.fda.gov` | **DNS failure (host outside the session's allowed network domains).** I stopped after three failures, as the tool message instructs. |
| WebSearch (metadata queries only) | Worked. Gives search-result summaries of pages I could not open. Treated as secondary evidence and labelled as such. |

To upgrade the secondary items in section 2 to primary checks, these hosts would have to be allowed in the session network settings: `api.crossref.org`, `epa.figshare.com`/`api.figshare.com`, `www.fda.gov`/`hfpappexternal.fda.gov`, `www.ncbi.nlm.nih.gov`/`ftp.ncbi.nlm.nih.gov`, `svn.r-project.org`/`cran.r-project.org`, `www.ebi.ac.uk`.

## 1. Re-check of all 19 reference entries (completeness and Chicago author-date format)

### 1a. Metadata re-check against PubMed (all fetched 2026-12-02)

Author lists, titles, journals, years, volumes, issues, page or article numbers and DOIs of these 14 entries match PubMed in 06: Arowolo and Suvorov; Davis 2025; Davis 2026; Doktorova; Filer; Grulke; Hu; Karmaus 2016; Karmaus 2017; Kosnik et al.; Kosnik and Reif; Maglott; Oki and Edwards; Richard. The first-pass corrections are all present in 06 (C. J. Mattingly, full Doktorova title, lower-case "tcpl", Davis 2026 advance-online note, Richard truncated to the first seven authors plus "et al.").

Two spelling points, neither changed:
- Grulke 2019: PubMed spells the third author "Thillanadarajah" (kept in 06, follows the Grulke record). Richard 2016 spells the same person "Thillainadarajah". I could not check the publisher page. If the authors can open the Elsevier page, confirm which spelling it uses.
- Richard 2016 has 18 authors, so the "first seven, then et al." rule applies. 06 follows it. No change.

### 1b. Formatting inconsistencies found in 06's reference list

| # | Issue | Where | Fix |
|---|---|---|---|
| F1 | **Journal titles are not italicised** (Chicago italicises journal titles). Only the NCBI title is italic. | All 15 journal entries | Italicise journal titles (applied in the list below). |
| F2 | R title is not italic; the R entry places the city as "Vienna" only. | R Core Team | Italic title; "Vienna, Austria" (the form R itself prints, per search results quoting the R CITATION file). |
| F3 | Volume and issue written "14(3)" with no space. Chicago 17 author-date writes "14 (3)". | Arowolo, Bates, Davis 2025, Filer, Hu, Richard, Maglott | Add the space (applied below). Internally consistent in 06, so this is a house-style choice if the journal uses a different style. |
| F4 | Maglott issue label "39(suppl_1)" is Oxford's machine label. PubMed gives "Database issue". | Maglott | "39 (Database issue)". |
| F5 | NCBI entry carries NLM style ("[Internet]", "Bethesda (MD)", "(US)"). | NCBI | "Bethesda, MD", drop "[Internet]" and "(US)". NCBI's own Books record confirms the title, publisher and "2010-" start date (see 2g). |
| F6 | EPA entry mixes a narrative sentence into the reference ("invitroDB v4.3 was released in August 2025") and puts the dataset title in quotation marks. | EPA | Dataset title in italics; put version and date in the version field; keep the release statement in the body text. |
| F7 | Page ranges are written in full ("939--949"). Chicago 17 prefers abbreviated ranges ("939--49"). | all | **Not changed.** Full ranges are applied consistently and are unambiguous. Choice for the authors. |
| F8 | "--" is the pandoc typographic notation for an en dash. | all ranges | Fine if the build uses pandoc smart typography. If the file is ever rendered raw, replace with "–". |
| F9 | Dates are day-month-year ("23 October 2026"). Chicago US style is "October 23, 2026". | Davis 2026, EPA, FDA | **Not changed.** The body text uses day-month-year throughout, so the list is consistent with it. |
| F10 | Davis 2026 uses "Advance online publication"; Chicago commonly writes "Published ahead of print". | Davis 2026 | **Not changed.** Both are understood and only one entry is affected. PubMed on 2026-12-02 still shows no volume, issue or pages (see 2e). |
| F11 | In-text citations use a comma between author and year ("Richard et al., 2016"). Chicago author-date omits it ("Richard et al. 2016"). | lines 28, 30, 56, 90, 106 | Not changed (body text is outside this task). Pick one convention; the narrative forms ("Hu et al. (2015)") are already correct. |
| F12 | In-text "U.S. EPA, 2025" does not match the list heading "U.S. Environmental Protection Agency". A reader looking for "U.S. EPA" in an alphabetical list will not find it under "U". | line 56 | Write "(U.S. Environmental Protection Agency, 2025)" in the text, or make the list entry start "U.S. EPA (U.S. Environmental Protection Agency)". |
| F13 | FDA entry has a year (2026) that I could not confirm as a publication year, and no "n.d." option is used. | FDA | See 2b. Not changed. |
| F14 | Completeness: all 19 entries are now cited in the body (R at line 90, NCBI at line 106, FDA and EPA at line 56). This closes the first pass's "never cited" item. The body names two further FDA inventories (SCOGS, Color Additives, line 56) that have no reference entries. | FDA | Authors to add entries or reword; I did not look them up. |
| F15 | "et al." rule: only Richard (18 authors) exceeds ten. 06 gives seven names plus "et al." Correct. Davis 2025 has 10 authors, all listed. Correct (the rule starts above ten). | | None. |

### 1c. Corrected list (formatting corrections that I verified; nothing here changes a fact)

Facts are unchanged from 06 except where noted in section 2. Page-range dashes use the file's "--" convention. Entries whose content could not be checked against a primary source (Bates, R Core Team, EPA, FDA) carry formatting changes only and are flagged in section 2.

```
Arowolo, O., and A. Suvorov. 2024. "Underexplored Molecular Mechanisms of Toxicity." *Journal of Xenobiotics* 14 (3): 939--949. https://doi.org/10.3390/jox14030052.

Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. "Fitting Linear Mixed-Effects Models Using lme4." *Journal of Statistical Software* 67 (1): 1--48. https://doi.org/10.18637/jss.v067.i01.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2025. "Comparative Toxicogenomics Database's 20th Anniversary: Update 2025." *Nucleic Acids Research* 53 (D1): D1328--D1334. https://doi.org/10.1093/nar/gkae883.

Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. J. Mattingly. 2026. "Comparative Toxicogenomics Database: Update 2027." *Nucleic Acids Research*. Advance online publication, 23 October 2026. https://doi.org/10.1093/nar/gkag1041.

Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. "A Semi-Automated Workflow for Adverse Outcome Pathway Hypothesis Generation: The Use Case of Non-Genotoxic Induced Hepatocellular Carcinoma." *Regulatory Toxicology and Pharmacology* 114: 104652. https://doi.org/10.1016/j.yrtph.2020.104652.

Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. "tcpl: The ToxCast Pipeline for High-Throughput Screening Data." *Bioinformatics* 33 (4): 618--620. https://doi.org/10.1093/bioinformatics/btw680.

Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. "EPA's DSSTox Database: History of Development of a Curated Chemistry Resource Supporting Computational Toxicology Research." *Computational Toxicology* 12: 100096. https://doi.org/10.1016/j.comtox.2019.100096.

Hu, B., E. Gifford, H. Wang, W. Bailey, and T. Johnson. 2015. "Analysis of the ToxCast Chemical-Assay Space Using the Comparative Toxicogenomics Database." *Chemical Research in Toxicology* 28 (11): 2210--2223. https://doi.org/10.1021/acs.chemrestox.5b00369.

Karmaus, A. L., D. L. Filer, M. T. Martin, and K. A. Houck. 2016. "Evaluation of Food-Relevant Chemicals in the ToxCast High-Throughput Screening Program." *Food and Chemical Toxicology* 92: 188--196. https://doi.org/10.1016/j.fct.2016.04.012.

Karmaus, A. L., T. D. Trautman, M. Krishan, D. L. Filer, and L. A. Fix. 2017. "Curation of Food-Relevant Chemicals in ToxCast." *Food and Chemical Toxicology* 103: 174--182. https://doi.org/10.1016/j.fct.2017.03.006.

Kosnik, M. B., A. Planchart, S. W. Marvel, D. M. Reif, and C. J. Mattingly. 2019. "Integration of Curated and High-Throughput Screening Data to Elucidate Environmental Influences on Disease Pathways." *Computational Toxicology* 12: 100094. https://doi.org/10.1016/j.comtox.2019.100094.

Kosnik, M. B., and D. M. Reif. 2019. "Determination of Chemical-Disease Risk Values to Prioritize Connections Between Environmental Factors, Genetic Variants, and Human Diseases." *Toxicology and Applied Pharmacology* 379: 114674. https://doi.org/10.1016/j.taap.2019.114674.

Maglott, D., J. Ostell, K. D. Pruitt, and T. Tatusova. 2011. "Entrez Gene: Gene-Centered Information at NCBI." *Nucleic Acids Research* 39 (Database issue): D52--D57. https://doi.org/10.1093/nar/gkq1237.

National Center for Biotechnology Information. 2010. *Entrez Programming Utilities Help*. Bethesda, MD: National Center for Biotechnology Information. https://www.ncbi.nlm.nih.gov/books/NBK25501/.

Oki, N. O., and S. W. Edwards. 2016. "An Integrative Data Mining Approach to Identifying Adverse Outcome Pathway Signatures." *Toxicology* 350--352: 49--61. https://doi.org/10.1016/j.tox.2016.04.004.

R Core Team. 2024. *R: A Language and Environment for Statistical Computing*. Vienna, Austria: R Foundation for Statistical Computing. https://www.R-project.org/.

Richard, A. M., R. S. Judson, K. A. Houck, C. M. Grulke, P. Volarath, I. Thillainadarajah, C. Yang, et al. 2016. "ToxCast Chemical Landscape: Paving the Road to 21st Century Toxicology." *Chemical Research in Toxicology* 29 (8): 1225--1251. https://doi.org/10.1021/acs.chemrestox.6b00135.

U.S. Environmental Protection Agency. 2025. *ToxCast Database (invitroDB)*. Version 14 (invitroDB v4.3 release), 3 September 2025. Figshare dataset. https://doi.org/10.23645/epacomptox.6062623.v14.

U.S. Food and Drug Administration. 2026. "Substances Added to Food (Formerly EAFUS)." Accessed November 2026. https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=FoodSubstances.
```

Two entries need the authors' decision before submission, see 2a (EPA title) and 2d (R year).

## 2. Items the first pass could not close

### 2a. EPA invitroDB figshare record (10.23645/epacomptox.6062623)

Status: **partly closed, secondary only** (figshare and EPA pages could not be opened: curl 403, WebFetch DNS failure).

- Version 14 is dated **2025-09-03 14:06** in the figshare version history (search-result text of the figshare page).
- EPA's Clowder release page for invitrodb v4.3 gives the suggested citation as "ToxCast invitrodb version 4.3. https://doi.org/10.23645/epacomptox.6062623.v14" (search-result summary of the page). This is EPA's own statement that **.v14 is the v4.3 release**. It was not available to the first pass.
- EPA's "Exploring ToxCast Data" page says the most recent ToxCast data are in invitrodb v4.3, released August 2025. The figshare upload (3 Sept 2025) is later than the stated release month. The reference should not call 3 September the release date; 06 words it correctly (version dated 3 Sept, release August).
- v4.3 release note (via the same search): 77 new endpoints and 873 chemicals added versus v4.2; processed with tcpl 3.3.0 and tcplfit2 0.1.8. Not needed in the reference.
- **Title conflict.** One search returned the figshare item title as "ToxCast Database: invitrodb version 4.3". Another returned a page header reading "invitrodb version 4.2" for the same record, which looks like an older cached version. The record's title changes with each version, so 06's "ToxCast Database (invitroDB)" (the URL slug) may not be the title of v14. **Not resolved.** Action for the authors: open `https://doi.org/10.23645/epacomptox.6062623.v14` and copy the title shown there. The most likely correct title, based on the first search, is "ToxCast Database: invitrodb version 4.3".
- The v14 figshare record is **not** a different thing from the `.bib` Clowder URL: the Clowder page is EPA's release-note host and quotes the same DOI. Use the DOI form in the list.

### 2b. FDA "Substances Added to Food (formerly EAFUS)"

Status: **partly closed, secondary only** (www.fda.gov not reachable).

- The page title and inventory exist. Official FDA page found in search results: `https://www.fda.gov/food/food-additives-petitions/substances-added-food-formerly-eafus`. The inventory replaced EAFUS in June 2018, holds roughly 4,000 substances, and is maintained by the Office of Food Additive Safety.
- The search-result URL for the portal is `https://hfpappexternal.fda.gov/scripts/fdcc/index.cfm` (no "www." and no `?set=FoodSubstances`). 06 uses `https://www.hfpappexternal.fda.gov/...?set=FoodSubstances`. **I could not confirm that the "www." host exists or that the `?set=FoodSubstances` query is a live link.** Action: open the URL from a browser; if it fails, drop "www." and use the FDA page URL above as a second citation.
- Date conflict: a search summary gave the portal's "last updated" date as **13 February 2025** (a cached snapshot). The `.bib` note (per first pass) says the downloaded file header is 2026-09-08. Both can be true if the inventory was updated since, but neither is confirmed. The year "2026" in the reference and in-text citation is therefore **unconfirmed as a publication year**. If the 2026 date is the file-header date of the authors' download, say so; otherwise use "n.d." and the accessed date.
- Not changed in 1c. SCOGS and Color Additives inventories (named in the body) still have no entries.

### 2c. Bates et al. 2015 (lme4)

Status: **still secondary only.** Not in PubMed (esearch by DOI returned 0). Crossref, Europe PMC and OpenAlex blocked.

Search results from several independent indexes (DOAJ record "Journal of Statistical Software (Oct 2015)", RePEc handle `jss:jstsof:v:067:i01`, arXiv 1406.5823 preprint, ETH Research Collection, JSS PDF listing) agree on title, DOI 10.18637/jss.v067.i01, volume 67 issue 1, and a publication date of 7 October 2015. The page range 1-48 comes from the first pass; this pass did not re-see it. I regard the entry as correct but not primary-verified.

### 2d. R Core Team: current form and year by version

Status: **form and years verified from release announcements (secondary: search-result summaries of mailing-list posts); CRAN CITATION file not opened (svn.r-project.org DNS failure).**

Current citation form (from a guide quoting `citation()` output, and from the R CITATION source as quoted in search results):
`R Core Team (2025). R: A Language and Environment for Statistical Computing. R Foundation for Statistical Computing, Vienna, Austria. <https://www.R-project.org/>`
The year printed is the year of the R release in use. **New:** an R-devel post of 27 March 2026 and the R 4.6.0 NEWS (search results) say the R citation now includes a DOI, `10.32614/R.manuals`. I have **not** resolved that DOI (doi.org blocked) and have not put it in the list; if the authors run `citation()` in R 4.6.x and it shows the DOI, add `https://doi.org/10.32614/R.manuals`.

| R version | Release date (from r-announce / r-help posts) | Year printed by `citation()` |
|---|---|---|
| 4.3.3 | 29 Feb 2024 ("R 4.3.3 is released", r-announce) | **2024** |
| 4.4.0 | 24 Apr 2024 | 2024 |
| 4.4.1 | June 2024 (r-help 2024-June) | 2024 |
| 4.4.2 | 2024 (r-announce 2024) | 2024 |
| 4.4.3 | 28 Feb 2025 | **2025** |
| 4.5.0 | 11 Apr 2025 | 2025 |
| 4.5.1 | June 2025 | 2025 |
| 4.5.2 | 31 Oct 2025 (reissued the same day; one third-party listing says 27 Nov 2025, the mailing list is more reliable) | 2025 |
| 4.5.3 | 11 Mar 2026 (r-announce) | **2026** |
| 4.6.0 | 24 Apr 2026 | 2026 |
| 4.6.1 | 24 Jun 2026 | 2026 |

Consequences for 06:
- "4.4.x" and "4.5.x" each straddle two years (4.4.3 is 2025; 4.5.3 is 2026), so a year cannot be chosen from the minor version alone.
- The decision log (per `01_methodology_summary.md`, `03_consistency_report.md`) says the reproduced models ran on **R 4.3.3** (so **2024** is correct for those runs) and step 14 on "R 4.4" (2024 only if 4.4.0-4.4.2); `renv.lock` declares 4.6.1 (2026). 06's "2024" is correct only if the reported model runs used R 4.3.3 or 4.4.0-4.4.2.
- Action: state the exact R version in Methods (line 90 currently names none) and take the year from `citation()` in that installation.

### 2e. Davis et al. 2026, "Update 2027"

Status: **closed as of 2026-12-02 (PubMed efetch/esummary).** PMID 42922360, DOI 10.1093/nar/gkag1041, pii gkag1041. Epub date 2026 Oct 23. Still **no volume, issue or pages assigned**. History: received 2 Sep, revised 30 Sep, accepted 1 Oct 2026. Nine authors, Strong absent: matches 06. The entry stands as "Advance online publication"; re-check PubMed once before submission.

### 2f. Maglott 2011 and gene2pubmed

Status: **not closed from a primary NCBI page.** Findings:
- Maglott et al. 2011 (PMC3013746, full text retrieved through E-utilities, searched for "gene2"): the term **gene2pubmed does not appear**. The paper says Entrez Gene records include "links to citations", the content is available "via NCBI's Entrez programming utilities (E-Utilities) and for bulk transfer by FTP", and it points to `ftp://ftp.ncbi.nlm.nih.gov/gene/README` as the description of the FTP files. So it supports "Entrez Gene links genes to PubMed citations" but **does not name or define gene2pubmed**.
- NCBI Bookshelf index (E-utilities, `db=books`): a search for "gene2pubmed" returns exactly one section, Gene Help › "Tips for Programmers" (accession NBK3841, section `EntrezGene.Tips_for_Programmers`; book "Gene Help [Internet]. Bethesda (MD): NCBI (US); 2005-"). That shows NCBI's Gene Help mentions the term in that section. **The section text could not be retrieved** (Bookshelf pages 403; efetch for `db=books` returns IDs only), so I cannot say what it states.
- The FTP README (the primary definition of the file) was blocked (403).
- Secondary descriptions (search results, third-party documentation such as the Bioconductor PubScore man page and InterMine): the file is `gene2pubmed.gz` under `ftp://ftp.ncbi.nlm.nih.gov/gene/DATA/`, with columns tax_id, GeneID, PubMed ID. Not NCBI documentation.
- Route question for the authors: line 106 says the counts were "retrieved with ... E-utilities". gene2pubmed is an FTP file, not an E-utilities product. If the gene-linked counts came from the FTP file, the sentence should say so; if they came from `elink` (gene to PubMed), say that instead.

### 2g. NCBI Entrez Programming Utilities Help (new: closed)

Status: **verified from NCBI's own Books records** (E-utilities `db=books` esummary, 2026-12-02). Book record "Entrez® Programming Utilities Help [Internet]", accession NBK25501, publication statement "Bethesda (MD): National Center for Biotechnology Information (US); 2010-." Corporate author NCBI; the "2010" start date in 06 is correct. The page itself was not opened. The NCBI record spells the title with an ® symbol, which is normally dropped.

## 3. Claim-to-source check for the four "partly" items

Status key: **Supports** the current 06 wording / **Partly** (06 still overreaches) / **Not checked again**.

| Claim in 06 | Source | Verdict now | Basis | Proposed wording the source does support |
|---|---|---|---|---|
| Line 28: "ToxCast program uses high-throughput in vitro assays to characterize chemical interactions with biological targets (Richard et al., 2016; Filer et al., 2017)" | Richard 2016, Filer 2017 | **Partly** | Richard abstract: ToxCast "is testing a large library of Agency-relevant chemicals using in vitro high-throughput screening (HTS) approaches to support the development of improved toxicity prediction models"; the paper is a review of the chemical library (history, contents, coverage). Filer abstract: tcpl "provide[s] a generalized platform for efficiently storing, normalizing and dose-response modeling of large high-throughput ... chemical screening data". Neither abstract mentions "interactions with biological targets". | "The U.S. Environmental Protection Agency's (EPA) ToxCast program screens a large library of chemicals in high-throughput in vitro assays (Richard et al., 2016), with the screening data normalized and dose-response modelled in the tcpl pipeline (Filer et al., 2017)." If the phrase about biological targets is wanted, it needs a source on ToxCast assay targets, which I did not find or verify. |
| Line 30: "Research attention, however, is uneven: it can concentrate on a small number of well-known molecules and mechanisms and leave many chemically sensitive genes underexplored (Arowolo and Suvorov, 2024)" | Arowolo and Suvorov 2024 | **Supports** the revised "can concentrate ... leave ... underexplored" wording; the unhedged "is uneven" is still slightly stronger than the source. | Abstract: "Social biases may concentrate the attention of researchers on a small number of well-known molecules/mechanisms leaving others underexplored" (framed as a view); their analysis combined published chemical-gene interaction data for 17,338 genes with per-gene publication counts for 19,243 human genes and found **1,110 underexplored genes highly sensitive to chemical exposures**. The "large share of chemical-gene literature" wording the first pass flagged is gone from 06, which resolves that overreach. | Optional tightening: "Research attention may be uneven: it can concentrate on a small number of well-known molecules and mechanisms and leave many chemically sensitive genes underexplored; one analysis of published chemical-gene interaction data against per-gene publication counts identified 1,110 such genes (Arowolo and Suvorov, 2024)." |
| Line 90: "we fitted logistic models with chemical and gene random intercepts (lme4; Bates et al., 2015)" | Bates et al. 2015 | **Partly** (conventional, but the cited paper's scope is linear models) | Search-result summary of the paper: it states that techniques for generalized linear and nonlinear mixed models "will be described separately in a future paper", and it restricts itself to linear mixed models. The paper is nevertheless the reference lme4's `citation("lme4")` returns, so this is the accepted way to cite the package. The text of the paper itself was not retrievable (jstatsoft.org not allowed). | "we fitted logistic mixed-effects models with chemical and gene random intercepts using the glmer function of the lme4 package (version 1.1.35; Bates et al., 2015) in R (R Core Team, 2024)". This cites the package, not the paper's linear-model method. Version number 1.1.35 is from the decision log via `01_methodology_summary.md`; the authors should confirm it for the models reported. |
| Line 106: "gene-linked counts (NCBI gene2pubmed; Maglott et al., 2011)" | Maglott et al. 2011 | **Partly** | See 2f: the paper describes Entrez Gene and its links to citations, but never names gene2pubmed. No NCBI page naming gene2pubmed as the gene-to-PubMed link file could be read. | "gene-linked counts (PubMed records linked to each NCBI Gene record, taken from the gene2pubmed file distributed with NCBI Gene; Maglott et al., 2011, describe the database)" or, shorter, "gene-linked counts (number of PubMed records linked to each gene in NCBI Gene [Entrez Gene]; Maglott et al., 2011)", with the file name and download date given in the Data and code availability section. State whether the file was downloaded by FTP or the counts were obtained with E-utilities. |

Other claims from the first pass's "supports" list were not re-checked.

## 4. Suggested additional citations (only PubMed-verified metadata)

"Verified" means the PubMed record exists, was fetched 2026-12-02, and the metadata below matches it. I read the abstract only; I did not read the full paper.

| Need (where) | Source | Status |
|---|---|---|
| ToxCast cytotoxicity-burst filtering (2.3) | Judson, R., K. Houck, M. Martin, A. M. Richard, T. B. Knudsen, I. Shah, S. Little, et al. 2016. "Analysis of the Effects of Cell Stress and Cytotoxicity on In Vitro Assay Activity Across a Diverse Chemical and Assay Space." *Toxicological Sciences* 152 (2): 323--339. https://doi.org/10.1093/toxsci/kfw092. | **Metadata verified** (PubMed 27208079; 21 authors, first seven listed per the Chicago rule; last author Thomas RS). PubMed's title carries the journal's "Editor's Highlight:" label, which I have left out; confirm at the publisher page. Abstract supports distinguishing specific activity from cell-stress/cytotoxicity-associated activity across 1,060 chemicals and 815 assay endpoints (activity rises at concentrations where cytotoxicity appears). The abstract does not use the words "cytotoxicity burst"; whether the body does I did not check. |
| Interpreting kappa magnitude ("moderate") | Landis, J. R., and G. G. Koch. 1977. "The Measurement of Observer Agreement for Categorical Data." *Biometrics* 33 (1): 159--174. | **Metadata verified** (PubMed 843571; no DOI in the record). The abstract describes generalized kappa-type statistics and does **not** state the 0.41-0.60 "moderate" band, so I cannot confirm from here that this paper is where those labels are defined. |
| Describing the kappa statistic | McHugh, M. L. 2012. "Interrater Reliability: The Kappa Statistic." *Biochemia Medica* 22 (3): 276--282. | **Metadata verified** (PubMed 23092060; no DOI in the record). Abstract describes kappa, credits Cohen (1960), and notes that Cohen's suggested interpretation may be too lenient for health research. Optional secondary reference. |
| Multiple-testing correction (Benjamini-Hochberg, 2.6, 3.2) | Noble, W. S. 2009. "How Does Multiple Testing Correction Work?" *Nature Biotechnology* 27 (12): 1135--1137. https://doi.org/10.1038/nbt1209-1135. | **Metadata verified** (PubMed 20010596). Tutorial, **not** the original Benjamini and Hochberg paper; content not read. Optional. |

Not added (could not be verified through PubMed or Europe PMC; Europe PMC is blocked, and PubMed title searches returned 0 hits):
- Cohen, J. 1960, *Educational and Psychological Measurement*: **not added.**
- Benjamini, Y., and Y. Hochberg. 1995, *Journal of the Royal Statistical Society: Series B*: **not added.**
- Efron, B., and R. J. Tibshirani. 1993, *An Introduction to the Bootstrap* (or a cluster-bootstrap reference): **not added.**
- Permutation-test text, Hanley and McNeil 1982 (ROC), a PubChem database paper: **not added** (not re-searched).
- Williams et al. 2017 (CompTox Dashboard), Stoeger et al. 2018, Haynes et al. 2018, Sayers et al. 2022: first-pass metadata-verified candidates, not re-checked here and not added.

## 5. What remains unverified after this pass

| Item | Why |
|---|---|
| Bates et al. 2015 (entry) | Not in PubMed; Crossref, Europe PMC, OpenAlex and jstatsoft.org not reachable. Secondary indexes agree. |
| R Core Team (entry) | Release dates and year rule confirmed from mailing-list summaries, but the CRAN/R CITATION file and the new DOI were not opened (svn.r-project.org, cran.r-project.org not reachable). Year depends on the R version actually used. |
| EPA invitroDB (entry) | figshare and EPA pages not reachable; v14 = v4.3 and 3 Sept 2025 date rest on search summaries of EPA's Clowder and figshare pages; record title conflicting. |
| FDA inventory (entry) | www.fda.gov and the portal not reachable; URL form, "www." host, and 2026 date unconfirmed. |
| gene2pubmed definition | NCBI README and Bookshelf text blocked. |
| Cohen 1960, Benjamini-Hochberg 1995, bootstrap text | Not verifiable through PubMed/Europe PMC; not added. |

Count: **4 reference entries** lack a primary-source check (each has secondary support), plus **1 claim** (gene2pubmed) without a readable primary NCBI definition and **3 suggested methods papers** left out as unverifiable. The other 15 entries are verified from PubMed or NCBI Books records.
