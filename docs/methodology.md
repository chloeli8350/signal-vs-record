# Revised Research Methodology

**Research title:** Do Experimental Bioactivity Signals Correspond to Curated
Toxicological Evidence? A Bias-Aware Analysis of EPA ToxCast and the
Comparative Toxicogenomics Database in FDA-Source Food-Use Chemicals

This is the full, pre-registered methodology document as provided by the
student and mentor. It is the authoritative specification for the pipeline:
`docs/decision_log.md` records amendments to it (dated, with what had and had
not been viewed at the time), and `CLAUDE.md` / `docs/FILE_MANIFEST.md`
summarize where the pipeline currently stands against it. Any AI assistant
drafting or reviewing scripts for this project should read this document in
full before writing code for a part of the pipeline it has not already
implemented, and should treat a conflict between this document and a script
as something to flag, not silently resolve.

## Proposed research question

To what extent is chemical–gene bioactivity observed in EPA ToxCast
associated with the presence of biologically compatible human chemical–gene
interactions in the Comparative Toxicogenomics Database (CTD), after
accounting for differences in assay opportunity and baseline chemical- and
gene-level representation?

## Proposed research objective

This study aims to develop and evaluate a reproducible computational
framework for comparing experimental chemical–gene bioactivity with curated
toxicological literature. By integrating FDA-source food-use chemical
records, EPA ToxCast assay data, and CTD chemical–gene interactions, the
study will investigate whether experimentally observed activity corresponds
to compatible curated evidence while accounting for biological measurement
differences, unequal assay coverage, and database representation biases. The
framework will also characterize chemical–gene pairs for which experimental
activity is observed but no compatible CTD record is identified under the
study's predefined criteria.

The study is hypothesis-generating. It will not interpret experimental
bioactivity as proof of human toxicity or the absence of a curated record as
evidence of safety.

## 1. Study design and analytical framework

This study will use a retrospective, observational computational toxicology
design to investigate the relationship between experimental chemical
bioactivity and curated human chemical–gene evidence.

The study will integrate four primary information sources: FDA-source
food-use chemical records to establish the chemical population; the EPA
Distributed Structure-Searchable Toxicity (DSSTox) database to resolve
chemical identities; EPA ToxCast/invitroDB assay-level data and assay
annotations to characterize experimental bioactivity; and the Comparative
Toxicogenomics Database (CTD) to determine whether corresponding human
chemical–gene relationships are represented in curated toxicological
literature.

The primary analytical unit is a **chemical–gene–relationship observation**:
one chemically resolved substance, one verified human gene, and one
predefined biological relationship category supported by the
assay-to-CTD compatibility crosswalk. A chemical–gene pair may contribute
more than one observation if its eligible ToxCast measurements support
multiple distinct biological relationship categories; these are evaluated
separately, not combined into a single activity measure. Each observation
includes only ToxCast assay endpoints compatible with its relationship
category. The CTD outcome indicates whether at least one qualifying curated
human chemical–gene interaction record representing that same relationship
category is present in the selected CTD release.

When multiple relationship categories exist for the same chemical–gene pair,
the resulting observations are treated as statistically related, not
independent; the statistical analysis evaluates this repeated-observation
structure when determining the model's dependence structure.

The analysis distinguishes three concepts, which are not interchangeable:

- **Experimental bioactivity** — a measurable response in an eligible
  ToxCast assay.
- **Curated evidence representation** — whether a corresponding compatible
  chemical–gene relationship appears in the selected CTD release.
- **Evidence coverage** — the extent to which experimental chemical–gene
  signals are represented in the selected curated dataset.

Experimental bioactivity is not interpreted as proof of toxicity, and
absence from CTD is not interpreted as evidence that a biological
relationship does not exist.

### Primary analytical unit and relationship-specific comparison

Chemical–gene observations are evaluated within predefined biological
relationship categories; a pair may have more than one eligible category,
and these are not automatically combined. Each primary observation
represents a chemical, a human gene, and a predefined relationship category
supported by the crosswalk. The activity measure includes only endpoints
compatible with that relationship category; the CTD outcome indicates
whether a matching curated record exists for that same category. This
prevents biologically distinct measurements from being combined merely
because they share chemical and gene identifiers. Repeated observations for
the same pair across categories are retained as related, not assumed
independent.

## 2. Data acquisition and version control

### 2.1 FDA-source food-use chemical records

The study population is assembled from selected FDA-derived food-use
chemical datasets. For each source record, the following is retained where
available: original chemical name, source database, source record
identifier, CAS Registry Number, original source category, relevant
source-specific qualifiers, and any documented identity or composition
uncertainty. Records from different FDA-source databases are consolidated
when they represent the same chemical identity, with original source
records remaining traceable through a source-to-master crosswalk.

These substances are referred to as FDA-source food-use chemicals.
Inclusion in an FDA-derived dataset is not automatically interpreted as
current FDA approval, authorization, or a determination of safety.

### 2.2 DSSTox chemical identity resolution

Chemical records are linked to DSSTox identifiers using verified chemical
identifiers, primarily exact CAS Registry Number matches. The
identity-resolution procedure assigns three categories:

- **Tier 1: Exact identity** — a unique chemical record can be linked to one
  verified DSSTox substance identifier without unresolved identity
  ambiguity.
- **Tier 2: Provisionally supported identity** — the match is supported by
  documented aliases, synonyms, or other cross-references but requires
  additional confirmation.
- **Tier 3: Unresolved or complex identity** — the source record represents
  a mixture, complex material, unresolved composition, ambiguous
  identifier, or multiple possible DSSTox substances.

CAS Registry Number matching is treated as an initial identifier-linkage
procedure, not sufficient proof of chemical identity. Candidate matches are
checked against DSSTox substance names, chemical descriptions, structural
information, and documented synonyms, with particular attention to salts,
isomers, mixtures, complex substances, and composition-dependent identities.

Distinct DSSTox substance identifiers are not merged solely because their
names are similar or their descriptions are related. Multiple FDA-source
records may be consolidated only when the underlying substance identity is
sufficiently established. Every identity decision retains the original
source identifiers, the selected DSSTox identifier, supporting evidence, and
any unresolved ambiguity.

**The primary analysis uses only Tier 1 substances.** The number and
characteristics of excluded Tier 2 and Tier 3 records are reported so that
the effects of identity restrictions remain transparent. Duplicate source
records are not treated as independent chemicals. Chemical identity
decisions, exclusions, and identifier crosswalks are retained for
reproducibility.

### 2.3 EPA ToxCast data

The study uses a verified EPA invitroDB release containing the required
assay-level concentration-response and activity information. Before
analysis, the exact release, publication date, source location, download
date, and file checksums are recorded; the local dataset is not assumed to
represent a particular release based solely on its filename.

Required information, where available: DSSTox substance identifier, assay
identifier, assay name and description, assay technology or biological
measurement type, intended target and target annotation, relevant NCBI Gene
ID, activity call and concentration-response information, model-fitting and
quality-control information, and cytotoxicity-related annotations or
reference data. Replicate sample records are evaluated and consolidated at
the appropriate assay-endpoint level; replicates are not counted as
independent biological confirmation.

### 2.4 ToxCast assay annotation resources

Official EPA assay annotations and target-mapping documentation determine
whether an assay can support a gene-level analysis. An assay's annotated
target does not automatically prove direct chemical binding or a direct
chemical–gene interaction. Each assay is reviewed for: whether the
biological measurement is sufficiently specific; whether its intended target
maps to a verified human NCBI Gene ID; whether the assay measures a
gene-specific molecular target, a broader pathway response, or a
nonspecific cellular response; and whether it has sufficient quality and
interpretability for the planned analysis.

Only assays meeting the pre-specified gene-mapping and
measurement-specificity requirements enter the primary gene-level analysis.
Broader pathway or target-family assays may be retained for separate
descriptive analyses when their biological meaning can be clearly
established. Assays with ambiguous or unsupported gene mappings are excluded
from the primary analysis.

### 2.5 CTD data

A dated CTD chemical–gene interaction release is downloaded and archived.
The primary CTD dataset contains curated chemical–gene interaction records
mapped to a verified chemical identifier, a verified human NCBI Gene ID, and
a documented CTD interaction-action category. Organism, interaction-action
information, chemical identifiers, gene identifiers, and supporting
references are retained. Only eligible human chemical–gene interaction
records contribute to the primary outcome; chemical–disease or gene–disease
associations are not substituted for curated chemical–gene interaction
records. The exact CTD release is used consistently throughout.

Chemical identifier integration between DSSTox and CTD uses a documented
cross-reference procedure; each study chemical must be linked to the
corresponding CTD chemical identifier using verifiable identifier or synonym
evidence. Chemical names alone are not sufficient evidence when multiple
substances could share similar names. The crosswalk retains the original
DSSTox identifier, the corresponding CTD chemical identifier, the supporting
identifier evidence, and the matching decision. Unmatched or ambiguous
identifiers are excluded from the primary CTD comparison and reported
separately. The crosswalk is manually audited for a pre-specified sample of
records.

## 3. Study population and eligibility criteria

The primary population consists of Tier 1 chemically resolved FDA-source
food-use substances with at least one eligible ToxCast assay mapped to a
sufficiently specific human gene target. A chemical is included only when
its identity links to one verified DSSTox substance, that identifier is
present in the selected ToxCast dataset, at least one eligible assay maps to
a verified human gene identifier, and the relevant assay information is
sufficiently interpretable.

A chemical–gene pair is included in the primary cross-database analysis only
when at least one eligible ToxCast assay measures a sufficiently specific
human gene-level target and its biological measurement maps to a predefined
primary-compatible CTD interaction category. Assays that support gene-level
interpretation but lack a defensible CTD compatibility mapping may be
retained for separate descriptive analyses but do not contribute to the
primary analysis.

The study retains all eligible genes, including genes with no corresponding
CTD record — the primary population is not restricted to genes already
represented in CTD, since that would systematically remove the experimental
signals needed to measure differences in evidence coverage. Exclusion
reasons are recorded at both the chemical and assay levels.

The primary study population therefore represents the subset of Tier 1
FDA-source food-use substances for which sufficiently specific and
interpretable human gene-level ToxCast assay information is available;
findings apply to this analytically eligible subset rather than
generalizing automatically to all FDA-source food-use substances. Chemicals
without eligible gene-level assay coverage remain part of the population
funnel and are characterized as excluded or insufficiently measured, not as
chemicals with no observed bioactivity.

## 4. ToxCast assay eligibility and activity characterization

### 4.1 Assay eligibility

An assay is eligible for the primary analysis only if its biological
measurement and target annotation support a defensible gene-level
comparison. Assays are classified into:

- **Category A: Gene-specific assays** — sufficiently specific, verified
  intended target mapped to a human gene or gene product. May enter the
  primary analysis, subject to biological compatibility review.
- **Category B: Broader pathway or target-family assays** — measure a
  broader pathway, signaling response, or target family without a
  sufficiently specific gene-level measurement. Excluded from the primary
  gene-level analysis unless a documented, defensible mapping can be
  established; may be considered in separate pathway-level analyses.
- **Category C: Nonspecific or ambiguous assays** — measure general
  cellular effects, have unresolved target mappings, or cannot be reliably
  associated with a specific human gene. Excluded from the primary
  gene-level analysis.

General viability and cytotoxicity assays are used for quality control and
cytotoxicity assessment, not treated as gene-specific activity evidence. The
assay eligibility table is finalized before CTD representation results are
examined.

For the primary gene-level analysis an assay must satisfy two separate
requirements: (1) its intended molecular target must be sufficiently
specific to support a verified human gene-level annotation, and (2) its
biological measurement must be sufficiently characterized to determine
whether a compatible CTD interaction category can be defined. A verified
target annotation alone does not establish eligibility — an assay that
identifies a gene but measures a response that cannot be meaningfully
compared with any predefined CTD interaction category is excluded from the
primary compatibility analysis (though it may be retained for descriptive
reporting). Human gene identifiers are assigned using documented target
annotations; assays requiring uncertain cross-species orthology assumptions
do not enter the primary analysis unless the mapping is independently
verified and explicitly justified.

### 4.2 Assay-level quality control

Eligible assay results are evaluated using official EPA activity-call
definitions, concentration-response information, model-fitting information,
and available quality-control annotations. The analysis distinguishes:
qualifying active results; evaluable inactive results; inconclusive or
unavailable results; and results excluded for assay-quality or annotation
concerns. A missing activity value is not automatically interpreted as an
inactive result. AC50 or BMD availability alone is not used as proof that an
assay produced a reliable positive or negative result.

### 4.3 Cytotoxicity assessment

Nonspecific cytotoxicity may contribute to apparent activity across
multiple ToxCast assays, so the primary activity characterization evaluates
whether observed responses can be distinguished from responses potentially
associated with generalized cellular toxicity.

Where the selected invitroDB release provides the required chemical-specific
cytotoxicity-burst information, the analysis uses the documented EPA
cytotoxicity-burst methodology and associated release annotations; the
precise source fields, interpretation rules, and association procedure are
recorded before the primary association analysis. A positive official assay
activity call does not automatically classify as gene-specific activity;
responses identified as potentially attributable to nonspecific cytotoxicity
do not qualify as strict gene-specific activity in the primary analysis.

The analysis distinguishes: qualifying activity not identified as
potentially cytotoxicity-associated; activity potentially associated with
the chemical-specific cytotoxicity-burst region; inconclusive cytotoxicity
classification; and activity for which cytotoxicity information is
unavailable. A response with unavailable cytotoxicity information is not
automatically classified as free of cytotoxicity-related influence — such
observations are flagged and follow the predefined eligibility rules. The
original assay-level activity calls and cytotoxicity classifications are
retained for independent reproduction of exclusions and decisions.

If the selected release does not provide sufficiently documented
cytotoxicity information to implement the intended filter, the study will
not describe the resulting activity measure as cytotoxicity-filtered;
instead the limitation is reported and the primary activity definition is
revised before examining CTD association results. A sensitivity analysis
compares the primary cytotoxicity-informed characterization with a broader
activity definition that does not apply the exclusion (a robustness
comparison, not an equally specific measure).

The cytotoxicity-burst estimate is a screening reference for potential
nonspecific activity, not a definitive biological boundary; responses near
or above the region are flagged for interpretation rather than assumed
nonspecific, and treatment follows documented release-specific procedures
evaluated through sensitivity analyses.

Before defining the primary activity measure, the selected invitroDB
release is checked against official EPA documentation to establish whether
the required cytotoxicity-burst estimates and annotations are available; the
source fields, interpretation, and classification procedure are documented
in a cytotoxicity crosswalk. If the required information is unavailable or
cannot be reliably linked, the study will not claim to have excluded
cytotoxicity-associated activity — the activity measure is instead described
as unfiltered with respect to cytotoxicity, with the limitation incorporated
into the primary interpretation.

### 4.4 Pair-level activity measurement

For each eligible chemical–gene pair, the study retains the complete set of
eligible assay endpoints, their activity classifications, assay-family
assignments, and cytotoxicity assessments.

The primary activity measure is the **family-balanced activity
proportion**, which summarizes the proportion of qualifying active
endpoints across represented assay families while preventing families with
many related endpoints from dominating the pair-level score. For each
chemical, gene, and relationship category, the proportion of qualifying
active endpoints is first calculated separately within each represented
assay family; the relationship-specific activity measure is the unweighted
mean of these family-specific proportions.

Formally, for chemical `c`, gene `g`, and eligible assay families
`f = 1, ..., F_cgr`:

```
A_cgr = (1 / F_cgr) * sum_f ( H_cgrf / N_cgrf )
```

where `A_cgr` is the family-balanced activity proportion for chemical `c`,
gene `g`, and relationship category `r`; `F_cgr` is the number of eligible
assay families represented; `H_cgrf` is the number of qualifying active
endpoints within family `f`; and `N_cgrf` is the number of evaluable
endpoints within family `f`. Only assay families with at least one
evaluable endpoint contribute; inconclusive or unavailable observations are
not counted as inactive.

The measure ranges from 0 to 1. Higher values indicate a greater proportion
of represented assay-family evidence meeting the predefined activity
criteria for the relationship category — it is **not** a probability of
toxicity, a measure of human exposure, or evidence that different assay
families provide independent biological confirmation. The activity measure
includes only endpoints satisfying the predefined compatibility
requirements for the corresponding relationship category.

The number of eligible endpoints, number of represented assay families, and
number of inconclusive observations are retained separately as
assay-opportunity variables, describing the amount and breadth of
experimental information contributing to each measure. Assay-family
definitions are established using documented annotations, biological
measurement characteristics, and assay technology information, and the
grouping procedure is documented before examining the primary CTD
association.

**Endpoint redundancy.** Multiple endpoints may measure overlapping
biological responses or use closely related technologies, so multiple
positive endpoints are not automatically independent biological findings.
The analysis examines endpoint descriptions, target annotations,
measurement characteristics, and technologies to identify substantially
overlapping endpoints; any grouping of redundant endpoints is documented
using predefined criteria rather than selected to strengthen the observed
association. A sensitivity analysis recalculates the activity measure using
documented representative endpoint groups where annotation evidence
supports it. Because the primary measure gives each assay family equal
weight, it estimates breadth across families rather than the overall
proportion of all individual endpoints that are active; an
endpoint-weighted activity proportion is evaluated as a sensitivity
analysis.

### 4.5 Descriptive activity classifications

For descriptive reporting and sensitivity analyses, pairs are also
categorized as: **Activity observed** (at least one eligible endpoint
produces a qualifying positive result); **No activity observed under
adequate assay opportunity** (no qualifying positive result, and the pair
meets a pre-specified minimum assay-opportunity criterion); **Mixed
evidence** (conflicting or materially inconsistent eligible endpoint
results); or **Insufficient or indeterminate evidence** (insufficient
evaluable assay opportunity, ambiguous annotations, or unresolved results).
The minimum assay-opportunity requirement is determined from the assay
inventory and documented before CTD outcomes are examined. A pair with no
observed positive result is not automatically called biologically inactive.

The primary statistical analysis uses the continuous family-balanced
activity proportion rather than depending on an arbitrary minimum number of
positive assay families. Alternative binary classifications — a lenient
any-positive definition and stricter evidence requirements — are evaluated
as sensitivity analyses.

## 5. CTD interaction compatibility and outcome definition

### 5.1 Biological compatibility framework

A ToxCast assay and a CTD interaction must represent sufficiently comparable
biological relationships before their correspondence can be assessed. A
shared chemical identifier and gene identifier alone is not sufficient
evidence of biological equivalence. Before the primary matching, a
documented compatibility framework records, for each eligible ToxCast assay
class: what biological process or molecular measurement the assay
represents; whether its target is a specific gene or gene product; whether
it measures binding, functional activity, expression, or another defined
response; which CTD interaction-action categories could represent a
meaningfully comparable relationship; and why each category is included or
excluded.

Illustrative framework:

| ToxCast measurement | Potentially compatible CTD relationship | Primary eligibility |
|---|---|---|
| Direct molecular binding assay | Compatible binding interaction | Only after measurement-level review |
| Gene-product functional assay | Compatible activity-related interaction | Only after measurement-level review |
| Gene-expression assay | Compatible expression-related interaction | Only when the assay actually measures expression |
| Broad pathway reporter | General pathway-related association | Not automatically eligible |
| General cytotoxicity assay | No sufficiently specific gene-level relationship | Excluded |

This table is a framework for developing the final crosswalk, not an
assertion that every category is automatically compatible. The compatibility
decision does not assume all assays associated with a gene are equivalent —
e.g. a gene-expression measurement is not automatically compatible with a
CTD interaction describing protein binding or functional activity, and a
broad pathway response is not automatically evidence of a direct
chemical–gene interaction. The final compatibility crosswalk records the
ToxCast assay class, biological measurement, target gene, CTD
interaction-action category, compatibility decision, and supporting
documentation. Exact CTD action values are taken from the selected CTD
release and its documentation, not inferred from abbreviated descriptions.
The crosswalk is finalized before the primary activity–representation
association is examined.

### 5.2 Compatibility review

The compatibility table is established before matching activity results
with CTD representation. Where possible, the student and research mentor
independently review the biological definitions of eligible assay classes
and proposed CTD interaction categories; disagreements are documented and
resolved through assay documentation and CTD definitions.

For each assay class, the review assigns one of three decisions:

- **Primary compatible** — measurement and CTD category represent
  sufficiently comparable biological relationships to support the primary
  analysis.
- **Related but not strictly compatible** — share a relevant biological
  context, but annotations don't establish the same specific relationship;
  reserved for secondary analyses.
- **Incompatible or indeterminate** — the biological relationship cannot be
  sufficiently established, or annotations are too ambiguous; excluded from
  the primary compatibility analysis.

A primary-compatible classification requires a documented scientific
rationale; shared chemical and gene identifiers alone are never sufficient.
If no sufficiently compatible CTD interaction category exists for an assay
class, that class is not included in the primary concordance analysis. If
the resulting compatible dataset is insufficient for a meaningful
inferential comparison, the study is narrowed to a descriptive
evidence-coverage analysis rather than relaxing compatibility rules after
seeing results.

### 5.3 CTD representation outcome

For each eligible chemical–gene–relationship observation, CTD representation
is coded 1 if at least one qualifying compatible curated human
chemical–gene interaction record representing the corresponding
relationship category exists in the selected CTD release, else 0. The
outcome is relationship-specific: a CTD record matching the chemical and
gene identifiers does not automatically qualify as positive — its organism
annotation, interaction-action category, and biological meaning must also
satisfy the predefined compatibility criteria for that observation. Each
CTD interaction-action category is evaluated against its corresponding
ToxCast relationship category, not treated as sufficient for all categories
associated with the pair.

A pair coded 0 for a relationship category may have no corresponding CTD
record at all, or may have a CTD record with matching identifiers that does
not satisfy the compatibility criteria — these are distinguished in
descriptive reporting; identifier-only correspondence does not qualify as a
positive primary outcome but is also not described as equivalent to having
no CTD record at all. Multiple supporting publications do not create
multiple binary observations for the same observation.

The primary outcome represents presence of a compatible curated record, not
the strength, direction, or biological significance of an experimental
effect. CTD representation is interpreted as an indicator of curated
literature representation, not independent validation of a biological
relationship — representation may be influenced by research attention,
publication availability, gene- and chemical-specific research activity,
curation practices, and terminology/identifier differences. A value of zero
indicates only that a compatible record was not identified under the
selected identifiers, relationship category, organism filter, and database
release — it does not establish absence of the biological relationship,
chemical safety, or absence of relevant experimental research. A value of
one establishes that a compatible curated record exists, but does not
independently confirm reproducibility, validity, or biological significance.

A separate descriptive analysis may report the number of supporting CTD
references for represented observations; reference counts are not treated
as independent observations or direct measures of biological evidence
strength, since multiple references may investigate overlapping findings.

**Research-attention and curation bias.** CTD representation may be
influenced by differences in research attention across chemicals and genes.
Gene- and chemical-level random effects may account for some systematic
differences but will not necessarily eliminate publication bias,
research-attention differences, or unmeasured curation-coverage variation.
Where available, descriptive measures of chemical- and gene-level CTD
reference coverage are examined to contextualize the primary findings.
Observed associations are interpreted as relationships between experimental
bioactivity characterization and curated literature representation, not
evidence that biological activity independently determines whether a
relationship is studied, published, or curated.

### 5.4 Levels of cross-database compatibility

Chemical–gene matches are classified into three levels:

- **Strict compatibility** — same standardized chemical and human gene, and
  the CTD interaction category and biological annotation establish a
  sufficiently specific, scientifically defensible relationship comparable
  to the gene-level relationship evaluated by ToxCast. Only strict matches
  contribute to the primary CTD representation outcome.
- **Related compatibility** — same chemical and gene, but the CTD record
  describes a broader, indirect, or otherwise related biological context
  rather than the same specific relationship. Retained for sensitivity
  analyses and descriptive reporting, not positive outcomes in the primary
  analysis.
- **Identifier-only correspondence** — identifiers match, but available
  interaction categories or annotations do not establish a defensible
  biological relationship. Documented but excluded from the primary
  biological compatibility analysis and sensitivity analyses.

Matching criteria are established before examining the activity–
representation association. The study quantifies the number and proportion
of pairs meeting each compatibility level; feasibility is evaluated using
the number of strict matches, distribution of represented/unrepresented
pairs, and chemical/gene coverage. If strict compatibility produces
insufficient outcome variation or inadequate coverage, the primary
analytical design is reconsidered rather than relaxing compatibility
criteria.

## 6. Pair-level dataset construction

After chemical identity resolution, assay eligibility review, activity
characterization, and CTD compatibility review, a single pair-level
analysis dataset is constructed. Each row represents one unique eligible
chemical–gene–relationship observation; a pair may contribute multiple rows
when more than one relationship category is supported by eligible
measurements — these are retained separately since their activity measures
and CTD outcomes refer to different biological relationships.

The dataset contains: DSSTox identifier; human NCBI Gene ID; relationship
category; compatible assay endpoints; eligible assay families;
family-balanced activity proportion (primary activity measure); evaluable
endpoint count; cytotoxicity classification; CTD representation (binary
outcome); CTD interaction-action category; CTD reference count;
chemical-level mean activity; within-chemical activity deviation; and
source-data version.

The primary analysis dataset contains one record per eligible observation
satisfying the predefined chemical identity, assay eligibility, and
assay-class compatibility requirements. Inclusion does not require an
observed CTD record — observations with no identified compatible record
remain and are coded `Y_cgr = 0`. Observations failing identity, eligibility,
or compatibility requirements may be retained in separate source-level or
descriptive datasets but do not enter the primary regression dataset.
Duplicate assay records, duplicate chemical source records, and multiple
CTD references do not create duplicate primary observations; separate
relationship categories for the same pair are retained as distinct
observations, identified via a shared chemical–gene pair identifier. The
dataset retains both the unique observation identifier and the underlying
pair identifier, allowing repeated observations to be identified and
appropriately accounted for.

## 7. Primary statistical analysis

### 7.1 Primary research hypothesis

Among eligible chemical–gene–relationship observations, a higher
family-balanced ToxCast activity proportion will be associated with greater
odds of a compatible curated CTD interaction being represented, after
accounting for measured assay opportunity and repeated observations across
chemicals and genes.

### 7.2 Primary statistical model

The primary analytical dataset may contain repeated relationship-category
observations for the same chemical–gene pair, so the primary model accounts
for the crossed structure of chemicals and genes and, where necessary,
repeated observations within pairs.

The pre-specified **primary candidate model** is a cross-classified
mixed-effects logistic regression, with chemical- and gene-level random
intercepts, a within-chemical activity component, a between-chemical
activity component, and measured assay-opportunity covariates:

```
logit[P(Y_cgr = 1)] =
    beta_0
  + beta_W * (A_cgr - Abar_c)
  + beta_B * Abar_c
  + beta_N * log(1 + N_cgr)
  + beta_F * F_cgr
  + gamma_r
  + u_c + v_g
```

where `Y_cgr` is the binary CTD representation outcome for chemical `c`,
gene `g`, relationship category `r`; `A_cgr` is the family-balanced activity
proportion for that observation; `Abar_c` is the mean activity proportion
across eligible observations for chemical `c` (the between-chemical
component); `A_cgr - Abar_c` is the within-chemical activity component;
`N_cgr` is the number of evaluable eligible endpoints; `F_cgr` is the number
of eligible assay families represented; `gamma_r` represents
relationship-category effects (if supported by the data); `u_c` and `v_g`
are chemical- and gene-specific random intercepts (normally distributed,
mean zero, separately estimated variances, subject to feasibility and
diagnostics); and `beta_0, beta_W, beta_B, beta_N, beta_F` are fixed-effect
coefficients.

If multiple relationship-category observations occur for the same pair, the
feasibility assessment determines whether an additional
chemical–gene-pair random intercept is required; it is included only if
necessary and estimable.

**`beta_W` (within-chemical) is the primary coefficient of interest**: the
association between an observation's activity score relative to that
chemical's average and the odds of compatible CTD representation,
conditional on the other terms. `beta_B` (between-chemical) is reported
separately and is not interchangeable with `beta_W`. Relationship-category
effects account for systematic differences across categories but are not
evidence that one category is intrinsically more biologically important.
Endpoint-count and assay-family terms account for measured differences in
experimental opportunity; their distributions, collinearity, and
relationship to the activity measure are examined before interpreting the
adjusted activity association.

The primary adjusted odds ratio is reported for a 0.10 absolute increase in
the within-chemical activity component: `OR_0.10 = exp(0.10 * beta_W)`, with
a 95% confidence interval. (0.10 is used because the activity proportion
ranges 0–1 and this increment is interpretable.)

The gene-level random intercept accounts for baseline differences in CTD
representation among genes but does not fully control for gene-specific
research attention, publication bias, or curation differences — these
limitations are considered in interpretation and sensitivity analyses. The
model estimates an observational association, not a causal effect. The
model above is the pre-specified candidate specification; its final
structure is confirmed through the association-blind feasibility assessment
(§7.6). Any necessary modification is documented and justified by the
observed dependence structure, data coverage, and model diagnostics, never
by the direction or significance of the primary association.

### 7.3 Model feasibility and diagnostics

The primary model is not assumed estimable merely because the dataset
contains many total observations. Before fitting, the following are
evaluated: number of unique chemicals, genes, chemical–gene pairs, and
chemical–gene–relationship observations; number of pairs with multiple
relationship categories; counts of represented/nonrepresented observations;
number of chemicals with CTD-representation variation; number of genes
represented across multiple chemicals; variation in activity within
chemicals; distribution of assay opportunity; missingness/collinearity among
predictors; and distribution across relationship categories.

**Sample size and informative-strata assessment.** The feasibility
assessment quantifies the number of informative chemicals — those
exhibiting both `Y_cgr = 1` and `Y_cgr = 0` across their eligible
observations — and informative genes, and separately evaluates informative
chemical–gene pairs (particularly where multiple relationship categories
exist for the same pair). No single threshold for informative counts
independently determines model suitability; the assessment considers
outcome variation, predictor distributions, number of independent
chemical/gene groups, repeated pair observations, convergence, and the
effective information available. If the proposed model cannot be estimated
reliably or produces uninformative uncertainty, the study reconsiders its
inferential scope and may proceed with a descriptive or exploratory
analysis rather than force an unstable primary model.

**Assay-opportunity dependence diagnostics.** The relationship between
`A_cgr` and assay-opportunity measures `N_cgr`/`F_cgr` is evaluated via
Spearman correlations, and endpoint/family-count distributions are compared
between CTD-represented and nonrepresented observations. Potential
collinearity is examined before retaining both variables.

**Repeated-observation dependence diagnostics.** The number and
distribution of pairs contributing multiple relationship-category
observations is quantified, and whether observations from the same pair
exhibit sufficient repeated structure to warrant an additional pair-level
random intercept is evaluated. The final dependence structure is selected
according to the actual data structure and model feasibility, never
according to which specification produces a more favorable association.

**Comparable assay-universe sensitivity analysis.** To evaluate whether the
estimated association is an artifact of unequal assay coverage, the
activity measure is recalculated within a restricted, standardized subset
of core assay families shared across a sufficiently broad portion of
eligible observations, and the primary model is re-estimated within this
restricted universe (provided sufficient outcome and predictor variation
remains).

Model convergence, separation, random-effect estimation, influential
observations, and sensitivity to highly represented chemicals or genes are
also examined; chemical strata with no informative variation are identified
and the number of informative chemicals is reported separately from the
total. If the model is unstable, the mentor and student reassess the
specification before interpreting results — a simpler model may be reported
descriptively/exploratorily but not presented as an adequately adjusted
primary result if it cannot account for the principal sources of
dependence.

### 7.4 Gene research attention

Gene research attention may influence the probability that a chemical–gene
relationship appears in CTD. The primary model addresses baseline
differences among genes through the gene-level random intercept. An
independent gene research-attention measure may be evaluated as a secondary
covariate only if a reproducible and sufficiently independent measure can
be established. Publication counts are not automatically considered
independent of CTD simply because they come from PubMed, since CTD is
itself based on curated literature and overlapping publications could
create circularity. If a suitable independent measure is unavailable, a
publication-count variable is not forced into the primary model; research
attention is instead discussed as a potential source of residual bias and
examined descriptively where defensible.

### 7.5 Statistical uncertainty

The primary analysis reports: adjusted odds ratio; 95% CI; number of unique
chemical–gene pairs; number of unique chemicals and genes; number of
informative chemical strata; and model convergence/diagnostic results. The
analysis accounts for repeated gene observations through the gene-level
random effect; additional cluster-based or resampling approaches are
evaluated if supported by the data structure and software. The significance
threshold and primary effect measure are specified before examining primary
results, and the effect estimate and its uncertainty are interpreted rather
than relying exclusively on a p-value.

### 7.6 Association-blind feasibility assessment

Before estimating the primary association, the preliminary dataset is
evaluated for chemical identity coverage, assay eligibility, biological
compatibility, outcome variation, repeated-observation structure, and
statistical feasibility — **without** using the direction, magnitude, or
significance of the primary association to alter eligibility criteria or
select a more favorable model.

The cross-classified mixed-effects logistic regression (§7.2) remains the
pre-specified primary model candidate; suitability is assessed using: the
number and distribution of eligible observations; availability of
within-chemical and within-gene variation; number of repeated
relationship-category observations per pair; distribution of
represented/nonrepresented observations; availability of sufficient
assay-opportunity information; model convergence and random-effect
estimation; and informativeness of the resulting uncertainty estimates.
Whether an additional pair-level grouping term or other dependence
structure is required is also evaluated, as is whether relationship-category
effects can be estimated reliably and whether the proposed assay-opportunity
covariates provide sufficiently distinct information to be retained
together.

If the proposed model cannot be estimated reliably, the study reports the
limitation and narrows its inferential claims rather than relaxing
biological compatibility requirements or selecting a model based on
favorable results. Any changes to the pre-specified candidate model are
documented with their methodological justification before interpreting the
primary association estimate.

## 8. Sensitivity and robustness analyses

### 8.1 Alternative activity definitions

The primary family-balanced activity proportion is compared with: an
endpoint-weighted activity proportion; a lenient any-qualifying-positive
definition; a stricter definition requiring stronger evidence across assay
families (if supported); and alternative treatments of inconclusive
results. Purpose: determine whether the primary association is sensitive to
how experimental activity is summarized.

### 8.2 Cytotoxicity sensitivity analysis

The primary activity characterization incorporates chemical-specific
cytotoxicity information only if the selected invitroDB release and its
official EPA documentation provide sufficiently reliable cytotoxicity-burst
estimates/annotations linkable to the relevant observations. If available,
the primary analysis uses the predefined cytotoxicity-informed
classification, and a broader (unfiltered) definition is evaluated as a
sensitivity analysis. If unavailable or unreliable, the primary activity
measure is explicitly described as unfiltered with respect to cytotoxicity,
the limitation is reported, and the interpretation reflects the possibility
that some observed responses may be associated with generalized cellular
effects. This determination is made before examining primary CTD
association results; absence of cytotoxicity annotations is not interpreted
as evidence that a response is independent of cytotoxicity.

### 8.3 CTD interaction compatibility

The primary analysis uses the narrow, pre-specified compatible interaction
subset. A broader CTD interaction definition may be examined separately to
determine whether conclusions depend on the compatibility rules; the
broader definition is not treated as equally biologically specific.

### 8.4 Chemical identity sensitivity

The primary analysis uses Tier 1 chemicals. A separate analysis may include
Tier 2 substances if their identity evidence is sufficient and inclusion
rules are documented. Tier 3 materials are not added simply to increase
sample size.

### 8.5 Model specification sensitivity

The primary mixed-effects model is compared with an alternative
specification where supported by the data — potentially a conditional
logistic model stratified by chemical with gene-aware inference, or a
cross-classified mixed-effects model with both chemical and gene random
intercepts. The choice of alternative is guided by the estimand, data
structure, model diagnostics, and mentor review. The analysis does not
select the model producing the most favorable association.

## 9. Computational, biological, and statistical validation

The study implements a structured validation framework distinguishing
computational correctness, biological annotation validity, and statistical
robustness. Successful computational processing is not interpreted as
evidence that all underlying biological annotations or curated relationships
are accurate.

### 9.1 Computational validation

ToxCast and CTD data-processing workflows undergo independent computational
checks verifying accuracy and reproducibility of data retrieval, identifier
standardization, record filtering, and database integration. ToxCast
processing is evaluated using independently documented assay examples and
reference chemicals; checks assess whether the pipeline correctly retrieves
identifiers, applies eligibility criteria, interprets official activity
calls, and incorporates quality-control/cytotoxicity information. CTD
processing is evaluated using a preselected set of chemical–gene records
with documented source identifiers, checking accurate cross-referencing,
preservation of interaction-action categories and organism annotations, and
correct application of the selected release and filtering criteria.
Additional checks examine duplicate records, unmatched identifiers,
unexpected record loss, and discrepancies between source and processed
record counts; selected processing steps are independently reproduced where
possible. These checks establish correct implementation of the specified
data-processing procedures, not the biological accuracy or completeness of
the underlying database annotations.

### 9.2 Biological annotation validation

Assay-to-gene mappings and CTD interaction classifications are evaluated for
biological specificity and compatibility. Selected ToxCast assay
annotations are reviewed against target descriptions, assay documentation,
and biological measurement characteristics for a defensible human
gene-level interpretation and appropriate exclusion of
pathway-level/nonspecific measurements. Selected CTD chemical–gene records
are examined to confirm the curated interaction category, organism
annotation, and identifiers satisfy the study's compatibility criteria.
Ambiguous mappings/classifications unsupported by available documentation
are flagged or excluded per the predefined eligibility rules.

### 9.3 ER/AR pathway case studies

EPA estrogen receptor (ER) and androgen receptor (AR) pathway data may be
used for targeted biological case studies to provide additional
interpretive context. Where required pathway scores, assay information, and
independently documented reference chemicals are available, the study
examines whether observed pathway-level patterns are consistent with
established reference expectations. CTD representation of ESR1- and
AR-related records may be examined descriptively. These case studies are
supplementary plausibility checks, not independent validation of the
primary CTD association (CTD representation is itself the outcome under
investigation).

### 9.4 Statistical validation and robustness

The primary statistical model is evaluated for appropriate specification,
underlying assumptions, and uncertainty estimation, including the suitability
of the selected outcome distribution and link function, potential
influential observations, and relevant sources of dependence. Sensitivity
analyses examine whether primary findings remain consistent under
alternative activity definitions, endpoint-weighting approaches,
cytotoxicity filters, and assay-family redundancy adjustments. Effect
estimates, confidence intervals, and model diagnostics are reported to
distinguish magnitude/uncertainty from statistical significance alone.

A restricted permutation test is considered only if a defensible
exchangeability structure can be established — the permutation design must
specify which activity labels can be exchanged while preserving the
relevant chemical, gene, and assay-opportunity structure, and the study
assesses whether sufficient valid permutations are possible and whether the
procedure preserves relevant data margins. A simple unrestricted shuffle of
activity labels is not used, since it could destroy the crossed
chemical–gene structure and produce an invalid null distribution. If a
valid constrained permutation procedure cannot be implemented, it is
omitted — the primary regression, diagnostics, and sensitivity analyses
remain the main inferential framework.

### 9.5 Interpretation of validation results

The three validation components are interpreted separately: computational
validation assesses data-processing/integration accuracy and
reproducibility; biological annotation validation assesses specificity and
defensibility of mappings/classifications; statistical validation assesses
appropriateness, robustness, and uncertainty of findings. Agreement across
components strengthens confidence in conclusions, but none independently
establishes biological causality or confirms that CTD captures all relevant
chemical–gene relationships.

## 10. Manual quality-control audit

A pre-specified sample of chemical identity matches, assay-to-gene
mappings, and CTD chemical–gene classifications undergoes manual
quality-control review. The sample is selected using a documented sampling
procedure before examining whether individual records support the primary
hypothesis, aiming to include relevant variation in chemical identity
matches, assay types, target annotations, and CTD matching outcomes.

The audit evaluates: agreement between source and DSSTox chemical
identities; correctness of chemical identifier cross-references and
standardized gene identifiers; specificity and accuracy of assay target
annotations; whether each assay supports the intended gene-level
interpretation; whether assay eligibility and QC classifications are
consistent with the predefined criteria; and whether CTD interaction
categories, organism annotations, and identifiers satisfy the study's
compatibility requirements.

The student and research mentor may independently review selected records
using the same predefined review criteria and available source
documentation. Disagreements are documented, investigated, and resolved
through review of the relevant source records and annotation evidence;
where appropriate, inter-reviewer agreement is quantified using raw
percentage agreement and Cohen's kappa, with confidence intervals reported
where sample sizes permit. The audit also documents unresolved mapping
ambiguities, incorrect identifier matches, and classification discrepancies;
identified errors are corrected per documented procedures, and affected
records are reprocessed when necessary. Audit findings characterize the
reliability and limitations of the integrated dataset rather than assuming
database annotations are error-free; the sampling procedure, review
criteria, discrepancies, and corrections are documented for reproducibility.

## 11. Feasibility assessment and analysis decision rules

A gene-level feasibility audit is completed before the primary statistical
analysis, quantifying: Tier 1 chemicals with at least one eligible
gene-specific ToxCast assay; unique eligible human genes; unique
chemical–gene pairs; distribution of assay opportunity across pairs;
active/inactive/mixed/indeterminate descriptive classifications; CTD
representation and nonrepresentation counts; number of chemicals with
informative outcome variation; number of genes appearing across multiple
chemicals; number of pairs remaining after CTD compatibility filtering; and
model stability under preliminary outcome-blind feasibility checks.

Statistical feasibility is evaluated using the actual observed data
structure and, where appropriate, simulation-based assessments of model
stability and detectable effect sizes, accounting for the number of unique
chemicals, genes, pairs, and observations; the distribution of CTD outcomes;
repeated observations within pairs; and variation in assay opportunity.

The study proceeds with the proposed primary inferential analysis only if:
chemical identities are sufficiently reliable; assay annotations support
meaningful human gene-level comparisons; the assay-to-CTD compatibility
crosswalk is scientifically defensible; sufficient observations remain
after applying strict compatibility requirements; there is adequate
variation in the primary outcome and explanatory variable; repeated
observations can be appropriately accounted for; the statistical model can
be estimated without serious instability; and the resulting uncertainty is
informative enough to support a scientifically useful conclusion.

**If these conditions are not met, the study is narrowed or reframed as a
descriptive evidence-coverage analysis. Methodological criteria are not
relaxed after observing which choices produce the most favorable result.**

(This is exactly what happened at the strict compatibility level — see
Amendment I in `docs/decision_log.md`: the mixed model was not estimable at
the strict level, so the primary analysis there became descriptive, per this
section.)

## 12. Data analysis and reporting

The final report includes a transparent population funnel documenting
records retained and excluded at each stage. Primary results include:
chemical identity and mapping statistics; number of eligible chemicals and
human genes; number of unique chemical–gene pairs; assay opportunity and
activity distributions; CTD representation proportions; primary adjusted
association estimate and 95% CI; model diagnostics and informative sample
sizes; results of the pre-specified sensitivity analyses; and mapping audit
results. Descriptive results distinguish observed experimental activity
from curated literature representation. The discussion considers
alternative explanations for observed concordance or nonconcordance,
including differences in assay coverage, biological measurement,
publication attention, chemical identity, and CTD curation. A statistically
significant association is not interpreted as proof that ToxCast activity
causes a biological effect in humans; a nonsignificant association is not
interpreted as proof that the databases contain no useful relationship.
Conclusions remain limited to the selected chemical population, assay
universe, CTD release, and matching criteria.

## 13. Reproducibility and research integrity

The study maintains a version-controlled repository containing: source-data
names, releases, retrieval dates, and checksums; chemical identity
crosswalks; assay eligibility and annotation decisions; cytotoxicity and
quality-control procedures; CTD compatibility crosswalk; pair-level dataset
construction scripts; statistical model code and diagnostics; sensitivity
analysis scripts; random seeds for stochastic procedures; figures, tables,
and data dictionaries. All exclusions, changes to the analysis plan, and
methodological decisions are documented. The student researcher retains
responsibility for understanding, verifying, and explaining every
analytical step. Research mentorship and any permitted computational or
AI-assisted support are acknowledged in accordance with competition
requirements.
