Revised Research Methodology
Research title
Do Experimental Bioactivity Signals Correspond to Curated Toxicological Evidence?
A Bias-Aware Analysis of EPA ToxCast and the Comparative Toxicogenomics Database in FDA-Source Food-Use Chemicals
Proposed research question
To what extent is chemical–gene bioactivity observed in EPA ToxCast associated with the presence of biologically compatible human chemical–gene interactions in the Comparative Toxicogenomics Database (CTD), after accounting for differences in assay opportunity and baseline chemical- and gene-level representation?
Proposed research objective
This study aims to develop and evaluate a reproducible computational framework for comparing experimental chemical–gene bioactivity with curated toxicological literature. By integrating FDA-source food-use chemical records, EPA ToxCast assay data, and CTD chemical–gene interactions, the study will investigate whether experimentally observed activity corresponds to compatible curated evidence while accounting for biological measurement differences, unequal assay coverage, and database representation biases. The framework will also characterize chemical–gene pairs for which experimental activity is observed but no compatible CTD record is identified under the study's predefined criteria.
The study is hypothesis-generating. It will not interpret experimental bioactivity as proof of human toxicity or the absence of a curated record as evidence of safety.


1. Study design and analytical framework
This study will use a retrospective, observational computational toxicology design to investigate the relationship between experimental chemical bioactivity and curated human chemical–gene evidence.
The study will integrate four primary information sources:
FDA-source food-use chemical records to establish the chemical population.
The EPA Distributed Structure-Searchable Toxicity (DSSTox) database to resolve chemical identities.
EPA ToxCast/invitroDB assay-level data and assay annotations to characterize experimental bioactivity.
The Comparative Toxicogenomics Database (CTD) to determine whether corresponding human chemical–gene relationships are represented in curated toxicological literature.
The primary analytical unit will be a chemical–gene–relationship observation. Each observation will consist of one chemically resolved substance, one verified human gene, and one predefined biological relationship category supported by the assay-to-CTD compatibility crosswalk.
A chemical–gene pair may contribute more than one observation if its eligible ToxCast measurements support multiple distinct biological relationship categories. These categories will be evaluated separately rather than combined into a single activity measure. Each observation will include only ToxCast assay endpoints determined to be compatible with its corresponding relationship category. The CTD outcome will indicate whether at least one qualifying curated human chemical–gene interaction record representing that same relationship category is present in the selected CTD release.
The primary outcome will therefore be whether a compatible CTD interaction is represented for a particular chemical–gene–relationship observation. The primary explanatory variable will represent the extent of qualifying ToxCast activity across eligible assay endpoints compatible with that same relationship category.
When multiple relationship categories are represented for the same chemical–gene pair, the resulting observations will be treated as statistically related rather than assumed to be independent. The statistical analysis will evaluate this repeated-observation structure when determining the appropriate dependence structure of the primary model.
The analysis will distinguish three concepts:
Experimental bioactivity: A measurable response in an eligible ToxCast assay.
Curated evidence representation: Whether a corresponding compatible chemical–gene relationship appears in the selected CTD release.
Evidence coverage: The extent to which experimental chemical–gene signals are represented in the selected curated dataset.
These concepts will not be treated as interchangeable. In particular, experimental bioactivity will not be interpreted as proof of toxicity, and absence from CTD will not be interpreted as evidence that a biological relationship does not exist.


Primary analytical unit and relationship-specific comparison
For the primary compatibility analysis, chemical–gene observations will be evaluated within predefined biological relationship categories. A chemical–gene pair may have more than one eligible relationship category, and these categories will not automatically be combined into a single activity measure.
Each primary analytical observation will therefore represent a chemical, a human gene, and a predefined biological relationship category supported by the assay-to-CTD compatibility crosswalk.
The ToxCast activity measure for each observation will include only eligible assay endpoints that are compatible with the corresponding relationship category. The CTD outcome will indicate whether at least one curated human chemical–gene interaction record matching that same relationship category is present in the selected CTD release.
This approach is intended to prevent biologically distinct measurements from being combined merely because they share chemical and gene identifiers. Repeated observations involving the same chemical–gene pair across multiple relationship categories will be retained as related observations, not assumed to be statistically independent.


2. Data acquisition and version control
2.1 FDA-source food-use chemical records
The study population will be assembled from the selected FDA-derived food-use chemical datasets.
For each source record, the following information will be retained where available:
Original chemical name.
Source database.
Source record identifier.
CAS Registry Number.
Original source category.
Relevant source-specific qualifiers.
Any documented identity or composition uncertainty.
Records from different FDA-source databases will be consolidated when they represent the same chemical identity. Original source records will remain traceable through a source-to-master crosswalk.
The study will refer to these substances as FDA-source food-use chemicals. Inclusion in an FDA-derived dataset will not automatically be interpreted as current FDA approval, authorization, or a determination of safety.
2.2 DSSTox chemical identity resolution
Chemical records will be linked to DSSTox identifiers using verified chemical identifiers, primarily exact CAS Registry Number matches.
The identity-resolution procedure will assign three categories:
Tier 1: Exact identity
A unique chemical record can be linked to one verified DSSTox substance identifier without unresolved identity ambiguity.
Tier 2: Provisionally supported identity
The match is supported by documented aliases, synonyms, or other cross-references but requires additional confirmation.
Tier 3: Unresolved or complex identity
The source record represents a mixture, complex material, unresolved composition, ambiguous identifier, or multiple possible DSSTox substances.
CAS Registry Number matching will be treated as an initial identifier-linkage procedure rather than sufficient proof of chemical identity. Candidate matches will be checked against available DSSTox substance names, chemical descriptions, structural information, and documented synonyms. Particular attention will be given to distinctions involving salts, isomers, mixtures, complex substances, and substances with potentially ambiguous or composition-dependent identities.

Distinct DSSTox substance identifiers will not be merged solely because their names are similar or because their records share a related chemical description. Multiple FDA-source records may be consolidated only when the underlying substance identity is sufficiently established. Every identity decision will retain the original source identifiers, the selected DSSTox identifier, supporting evidence, and any unresolved ambiguity.

The primary analysis will use only Tier 1 substances. The number and characteristics of excluded Tier 2 and Tier 3 records will be reported so that the effects of identity restrictions on the study population remain transparent.
Duplicate source records will not be treated as independent chemicals. Chemical identity decisions, exclusions, and identifier crosswalks will be retained for reproducibility.
2.3 EPA ToxCast data
The study will use a verified EPA invitroDB release containing the required assay-level concentration-response and activity information.
Before analysis, the exact release, publication date, source location, download date, and file checksums will be recorded. The local dataset will not be assumed to represent a particular release based solely on its filename.
The required information will include, where available:
DSSTox substance identifier.
Assay identifier.
Assay name and description.
Assay technology or biological measurement type.
Intended target and target annotation.
Relevant NCBI Gene ID.
Activity call and concentration-response information.
Model-fitting and quality-control information.
Cytotoxicity-related annotations or reference data.
Replicate sample records will be evaluated and consolidated at the appropriate assay-endpoint level. Replicates will not be counted as independent biological confirmation.
2.4 ToxCast assay annotation resources
Official EPA assay annotations and relevant target-mapping documentation will be used to determine whether an assay can support a gene-level analysis.
An assay's annotated target will not automatically be interpreted as proof of direct chemical binding or a direct chemical–gene interaction.
Each assay will be reviewed according to:
Whether the biological measurement is sufficiently specific.
Whether its intended target can be mapped to a verified human NCBI Gene ID.
Whether the assay measures a gene-specific molecular target, a broader pathway response, or a nonspecific cellular response.
Whether the assay has sufficient quality and interpretability for the planned analysis.
Only assays meeting the pre-specified gene-mapping and measurement-specificity requirements will enter the primary gene-level analysis.
Broader pathway or target-family assays may be retained for separate descriptive analyses when their biological meaning can be clearly established. Assays with ambiguous or unsupported gene mappings will be excluded from the primary analysis.
2.5 CTD data
A dated CTD chemical–gene interaction release will be downloaded and archived.
The primary CTD dataset will contain curated chemical–gene interaction records that can be mapped to:
A verified chemical identifier corresponding to the study substance.
A verified human NCBI Gene ID.
A documented CTD interaction-action category.
The organism, interaction-action information, chemical identifiers, gene identifiers, and supporting references will be retained.
Only eligible human chemical–gene interaction records will contribute to the primary outcome. Relationships inferred from other database categories, such as chemical–disease or gene–disease associations, will not be substituted for curated chemical–gene interaction records.
The exact CTD release will be used consistently throughout the primary analysis.

Chemical identifier integration between DSSTox and CTD will use a documented cross-reference procedure. Each study chemical must be linked to the corresponding CTD chemical identifier using verifiable identifier or synonym evidence. Chemical names alone will not be treated as sufficient evidence when multiple substances could share similar names.

The crosswalk will retain the original DSSTox identifier, the corresponding CTD chemical identifier, the supporting identifier evidence, and the matching decision. Unmatched or ambiguous chemical identifiers will be excluded from the primary CTD comparison and reported separately. The crosswalk will be manually audited for a pre-specified sample of records.

3. Study population and eligibility criteria
The primary population will consist of Tier 1 chemically resolved FDA-source food-use substances with at least one eligible ToxCast assay mapped to a sufficiently specific human gene target.
A chemical will be included only when:
Its identity can be linked to one verified DSSTox substance.
Its DSSTox identifier is present in the selected ToxCast dataset.
At least one eligible assay can be mapped to a verified human gene identifier.
The relevant assay information is sufficiently interpretable for activity characterization.
A chemical–gene pair will be included in the primary cross-database analysis only when at least one eligible ToxCast assay measures a sufficiently specific human gene-level target and its biological measurement can be mapped to a predefined primary-compatible CTD interaction category. Assays that support gene-level interpretation but lack a defensible CTD compatibility mapping may be retained for separate descriptive analyses but will not contribute to the primary analysis.
The study will retain all eligible genes, including genes with no corresponding CTD record.
The primary population will not be restricted to genes already represented in CTD. Such a restriction would systematically remove the experimental signals needed to measure differences in evidence coverage.
Exclusion reasons will be recorded at both the chemical and assay levels.

The primary study population represents the subset of Tier 1 FDA-source food-use substances for which sufficiently specific and interpretable human gene-level ToxCast assay information is available. Consequently, the study's findings will apply to this analytically eligible subset rather than automatically generalizing to all FDA-source food-use substances.

Chemicals without eligible gene-level assay coverage will remain part of the population funnel and will be characterized as excluded or insufficiently measured, rather than being treated as chemicals with no observed bioactivity. The study will report how the eligibility restrictions affect the number and types of chemicals retained for analysis.

4. ToxCast assay eligibility and activity characterization
4.1 Assay eligibility
An assay will be eligible for the primary analysis only if its biological measurement and target annotation support a defensible gene-level comparison.
Assays will be classified into the following categories:
Category A: Gene-specific assays
Assays with a sufficiently specific, verified intended target that can be mapped to a human gene or gene product.
These assays may enter the primary analysis, subject to biological compatibility review.
Category B: Broader pathway or target-family assays
Assays that measure a broader biological pathway, signaling response, or target family without establishing a sufficiently specific gene-level measurement.
These assays will be excluded from the primary gene-level analysis unless a documented, scientifically defensible mapping can be established. They may be considered in separate pathway-level analyses.
Category C: Nonspecific or ambiguous assays
Assays that measure general cellular effects, have unresolved target mappings, or cannot be reliably associated with a specific human gene.
These assays will be excluded from the primary gene-level analysis.
General viability and cytotoxicity assays will be used for quality control and cytotoxicity assessment rather than treated as gene-specific activity evidence.
The assay eligibility table will be finalized before CTD representation results are examined.

For the primary gene-level analysis, an assay must satisfy two separate requirements: (1) its intended molecular target must be sufficiently specific to support a verified human gene-level annotation, and (2) its biological measurement must be sufficiently characterized to determine whether a compatible CTD interaction category can be defined.

A verified target annotation alone will not establish eligibility for the primary cross-database comparison. Assays that identify a gene but measure a biological response that cannot be meaningfully compared with any predefined CTD interaction category will be excluded from the primary compatibility analysis. These assays may be retained for separate descriptive reporting.

Human gene identifiers will be assigned using documented target annotations. Assays requiring uncertain cross-species orthology assumptions will not enter the primary analysis unless the mapping is independently verified and explicitly justified.
4.2 Assay-level quality control
Eligible assay results will be evaluated using the official EPA activity-call definitions, concentration-response information, model-fitting information, and available quality-control annotations.
The analysis will distinguish:
Qualifying active results.
Evaluable inactive results.
Inconclusive or unavailable results.
Results excluded because of assay-quality or annotation concerns.
A missing activity value will not automatically be interpreted as an inactive result.
The study will not use AC50 or BMD availability alone as proof that an assay produced a reliable positive or negative result.
4.3 Cytotoxicity assessment
Nonspecific cytotoxicity may contribute to apparent activity across multiple ToxCast assays. Therefore, the primary activity characterization will evaluate whether observed assay responses can be distinguished from responses potentially associated with generalized cellular toxicity.
Where the selected invitroDB release provides the required chemical-specific cytotoxicity-burst information, the analysis will use the documented EPA cytotoxicity-burst methodology and associated release annotations. The precise source fields, interpretation rules, and procedures used to associate cytotoxicity information with individual chemical–assay observations will be recorded before the primary association analysis.
An assay response will not automatically be classified as gene-specific activity solely because the official assay activity call is positive. Responses identified by the documented cytotoxicity assessment as potentially attributable to nonspecific cytotoxicity will not qualify as strict gene-specific activity in the primary analysis.
The analysis will distinguish among:
Qualifying activity not identified as potentially associated with nonspecific cytotoxicity.
Activity potentially associated with the chemical-specific cytotoxicity-burst region.
Inconclusive cytotoxicity classification.
Activity for which the required cytotoxicity information is unavailable.
A response with unavailable cytotoxicity information will not automatically be classified as free of cytotoxicity-related influence. Such observations will be flagged, and their treatment in the primary analysis will follow the predefined eligibility rules.
The original assay-level activity calls and cytotoxicity classifications will be retained so that exclusions and decisions can be independently reproduced.
If the selected release does not provide sufficiently documented cytotoxicity information to implement the intended filter, the study will not describe the resulting activity measure as cytotoxicity-filtered. Instead, the availability limitation will be reported, and the primary activity definition will be revised before examining the CTD association results.
A sensitivity analysis will compare the primary cytotoxicity-informed activity characterization with a broader activity definition that does not apply the same cytotoxicity exclusion. The broader analysis will be interpreted as a robustness comparison rather than as an equally specific measure of gene-level activity.
The cytotoxicity-burst estimate will be used as a screening reference for potential nonspecific activity rather than as a definitive biological boundary. Responses near or above the estimated cytotoxicity region will be flagged for interpretation, and the analysis will not assume that crossing this threshold independently establishes that an assay response is nonspecific. The treatment of these observations will follow documented release-specific procedures and will be evaluated through sensitivity analyses.

Before defining the primary activity measure, the selected invitroDB release will be checked against the official EPA documentation to establish whether the required cytotoxicity-burst estimates and associated chemical-specific annotations are available. The source fields, release-specific interpretation, and observation-level classification procedure will be documented in a cytotoxicity crosswalk. If the required information is not available or cannot be linked reliably to the assay observations, the study will not claim to have excluded cytotoxicity-associated activity. The resulting activity measure will instead be explicitly described as unfiltered with respect to cytotoxicity, and this limitation will be incorporated into the primary interpretation.

4.4 Pair-level activity measurement
For each eligible chemical–gene pair, the study will retain the complete set of eligible assay endpoints, their activity classifications, their assay-family assignments, and their cytotoxicity assessments.
The primary activity measure will be the family-balanced activity proportion. This measure will summarize the proportion of qualifying active endpoints across represented assay families while preventing assay families containing large numbers of related endpoints from automatically dominating the pair-level activity score.
For each chemical, gene, and predefined relationship category, the proportion of qualifying active endpoints will first be calculated separately within each represented assay family. The relationship-specific activity measure will then be calculated as the unweighted mean of these family-specific proportions.


Formally, for chemical (c), gene (g), and eligible assay families (f=1,\ldots,F_{cg}):
[
A_{cgr} =
\frac{1}{F_{cgr}}
\sum_{f=1}^{F_{cgr}}
\frac{H_{cgrf}}{N_{cgrf}}
]
where:
(A_{cgr}) is the family-balanced activity proportion for chemical (c), gene (g), and relationship category (r).
(F_{cgr}) is the number of eligible assay families represented for that observation.
(H_{cgrf}) is the number of qualifying active endpoints within assay family (f).
(N_{cgrf}) is the number of evaluable endpoints within assay family (f).
Only assay families containing at least one evaluable endpoint will contribute to the calculation. Inconclusive or unavailable observations will not be counted as inactive results.
The measure ranges from zero to one. Higher values indicate that a greater proportion of the represented assay-family evidence meets the predefined activity criteria for the specified biological relationship category. It is not a probability of toxicity, a measure of human exposure, or evidence that different assay families provide independent biological confirmation.
The activity measure will include only endpoints that satisfy the predefined compatibility requirements for the corresponding relationship category. Assays that support a gene-level interpretation but do not support a defensible relationship-specific comparison will not contribute to the primary activity score. Such assays may be retained for separate descriptive analyses.
The number of eligible endpoints, number of represented assay families, and number of inconclusive observations will be retained separately as assay-opportunity variables. These variables will describe the amount and breadth of experimental information contributing to each relationship-specific activity measure.
Assay-family definitions will be established using documented assay annotations, biological measurement characteristics, and assay technology information. The grouping procedure will be documented before examining the primary CTD association.

Endpoint redundancy
Multiple endpoints may measure overlapping biological responses or use closely related assay technologies. Consequently, multiple positive endpoints will not automatically be interpreted as independent biological findings.
The analysis will examine endpoint descriptions, target annotations, measurement characteristics, and assay technologies to identify substantially overlapping endpoints. Any grouping of redundant endpoints will be documented using predefined criteria rather than selected according to whether it strengthens the observed association.
A sensitivity analysis will recalculate the activity measure using documented representative endpoint groups where sufficient annotation evidence supports this approach. Results will be compared with the original endpoint-level activity measure.
Assay-family representation will be interpreted as a measure of the breadth of available experimental evidence, not proof of independent biological replication. Because the primary measure gives each represented assay family equal weight, it estimates breadth across assay families rather than the overall proportion of all individual endpoints that are active. An endpoint-weighted activity proportion will therefore be evaluated as a sensitivity analysis.



4.5 Descriptive activity classifications
For descriptive reporting and sensitivity analyses, pairs will also be categorized.
Activity observed: At least one eligible endpoint produces a qualifying positive activity result.
No activity observed under adequate assay opportunity: No qualifying positive result is observed, and the pair meets a pre-specified minimum assay-opportunity criterion.
Mixed evidence: Eligible endpoints produce conflicting activity results or materially inconsistent evidence.
Insufficient or indeterminate evidence: The pair does not have sufficient evaluable assay opportunity, has ambiguous annotations, or contains unresolved results.
The minimum assay-opportunity requirement will be determined from the assay inventory and documented before CTD outcomes are examined.
A pair with no observed positive result will not automatically be called biologically inactive.
The primary statistical analysis will use the continuous family-balanced activity proportion rather than depend on an arbitrary minimum number of positive assay families.
Alternative binary classifications, including a lenient any-positive definition and stricter evidence requirements, will be evaluated as sensitivity analyses.

5. CTD interaction compatibility and outcome definition
5.1 Biological compatibility framework
A central methodological requirement is that a ToxCast assay and a CTD interaction must represent sufficiently comparable biological relationships before their correspondence can be assessed.
A shared chemical identifier and gene identifier alone will not be considered sufficient evidence of biological equivalence.
Before performing the primary matching, a documented compatibility framework will be created.
For each eligible ToxCast assay class, the framework will record:
What biological process or molecular measurement the assay represents.
Whether its target is a specific gene or gene product.
Whether the assay measures binding, functional activity, expression, or another defined biological response.
Which CTD interaction-action categories could represent a meaningfully comparable relationship.
Why each selected interaction category is included or excluded.
An illustrative compatibility framework is:
ToxCast measurement
Potentially compatible CTD relationship
Primary eligibility
Direct molecular binding assay
Compatible binding interaction
Only after measurement-level review
Gene-product functional assay
Compatible activity-related interaction
Only after measurement-level review
Gene-expression assay
Compatible expression-related interaction
Only when the assay actually measures expression
Broad pathway reporter
General pathway-related association
Not automatically eligible
General cytotoxicity assay
No sufficiently specific gene-level relationship
Excluded

The table is a framework for developing the final crosswalk, not an assertion that every category is automatically compatible.
The compatibility framework will operate at the assay-measurement level rather than relying exclusively on shared chemical and gene identifiers.
For each eligible ToxCast assay class, the study will identify the specific biological measurement and determine whether any CTD interaction-action categories represent a sufficiently comparable relationship. Compatibility will be based on the biological meaning of the measurement and the documented meaning of the CTD interaction category.
The compatibility decision will not assume that all assays associated with a particular gene are equivalent. For example, a gene-expression measurement will not automatically be treated as compatible with a CTD interaction describing protein binding or functional activity. Similarly, a broad pathway response will not automatically be treated as evidence of a direct chemical–gene interaction.
The final compatibility crosswalk will record the ToxCast assay class, biological measurement, target gene, CTD interaction-action category, compatibility decision, and supporting documentation. Exact CTD action values will be taken from the selected CTD release and its documentation rather than inferred from abbreviated or ambiguous descriptions.
The crosswalk will be finalized before the primary activity–representation association is examined.

5.2 Compatibility review
The compatibility table will be established before matching ToxCast activity results with CTD representation.
Where possible, the student and research mentor will independently review the biological definitions of the eligible assay classes and proposed CTD interaction categories.
Disagreements will be documented and resolved through reference to assay documentation and CTD definitions.
The final crosswalk will identify:
Primary compatible interaction categories.
Categories excluded from the primary analysis.
Broader categories reserved for sensitivity analyses.
Assay classes that cannot support a defensible gene-level comparison.
If no sufficiently compatible CTD interaction category exists for an assay class, that class will not be included in the primary concordance analysis.
If the resulting compatible dataset is insufficient for a meaningful inferential comparison, the study will be narrowed to a descriptive evidence-coverage analysis rather than relaxing compatibility rules after seeing the results.

For each assay class, the compatibility review will assign one of three decisions:
Primary compatible: The assay measurement and CTD interaction category represent sufficiently comparable biological relationships to support the primary analysis.
Related but not strictly compatible: The assay and CTD record share a relevant biological context, but the available annotations do not establish the same specific relationship. These records will be reserved for secondary analyses.
Incompatible or indeterminate: The biological relationship cannot be sufficiently established, or the available annotations are too ambiguous to support comparison. These records will be excluded from the primary compatibility analysis.
A primary-compatible classification will require a documented scientific rationale. Shared chemical and gene identifiers alone will never be sufficient.
If an assay class cannot be mapped to a compatible CTD interaction category, its observations may be retained for descriptive ToxCast analyses but will not contribute to the primary cross-database concordance analysis.

5.3 CTD representation outcome
For each eligible chemical–gene–relationship observation, CTD representation will be coded as:
1: At least one qualifying compatible curated human chemical–gene interaction record representing the corresponding relationship category exists in the selected CTD release.
0: No qualifying compatible curated human chemical–gene interaction record representing that relationship category is identified in the selected CTD release.
The primary outcome will be relationship-specific. A CTD record matching the chemical and gene identifiers will not automatically qualify as a positive outcome. Its organism annotation, interaction-action category, and biological meaning must also satisfy the predefined compatibility criteria for the corresponding observation.
A chemical–gene pair may have multiple CTD interaction-action categories. Each category will be evaluated against its corresponding ToxCast relationship category rather than treating the presence of any CTD interaction as sufficient evidence for all categories associated with that pair.
A pair coded as zero for a particular relationship category may have no corresponding CTD record, or it may have a CTD record with matching chemical and gene identifiers that does not satisfy the predefined biological compatibility criteria. These situations will be distinguished in descriptive reporting. Identifier-only correspondence will not qualify as a positive primary outcome, but it will also not be described as equivalent to having no CTD record at all.
Multiple supporting publications will not create multiple binary observations for the same chemical–gene–relationship category.
The primary outcome will represent the presence of a compatible curated record rather than the strength, direction, or biological significance of an experimental effect. In particular, a positive ToxCast activity call will not be interpreted as establishing the direction of a gene-expression change or the direction of a CTD interaction unless the underlying assay measurement explicitly supports that interpretation.
CTD representation will be interpreted as an indicator of curated literature representation, not as independent validation of a biological relationship. Because CTD is a manually curated literature resource, representation may be influenced by differences in research attention, publication availability, gene-specific research activity, chemical study frequency, curation practices, and the terminology and identifiers used to describe reported relationships.
A value of zero will therefore indicate only that a compatible record was not identified under the selected chemical and gene identifiers, relationship category, organism filter, and database release. It will not establish that the biological relationship is absent, that the chemical is safe, or that no relevant experimental research exists.
Similarly, a value of one will establish that a compatible curated record exists, but will not independently confirm the reproducibility, validity, or biological significance of the reported relationship.
A separate descriptive analysis may report the number of supporting CTD references for represented observations. Reference counts will not be treated as independent observations or as direct measures of biological evidence strength, since multiple references may investigate overlapping findings and publication frequency may reflect research attention rather than independent biological confirmation.
The primary analysis will therefore evaluate whether the extent of experimentally observed ToxCast activity is associated with the presence of a compatible curated CTD record for the same predefined biological relationship category.
The analysis will not determine whether a chemical–gene relationship is biologically true, whether an experimentally observed response occurs in humans, or whether a CTD record independently validates a ToxCast result. Instead, it will characterize the correspondence between two distinct forms of information: experimental bioactivity measurements and curated representation of chemical–gene relationships in scientific literature.

Research-attention and curation bias
CTD representation may be influenced by differences in research attention across chemicals and genes, including publication frequency, historical research interest, and database curation practices.
Although gene-level and chemical-level random effects may account for some systematic differences associated with repeatedly observed chemicals and genes, they will not necessarily eliminate publication bias, research-attention differences, or unmeasured variation in curation coverage.
Where available, descriptive measures of chemical- and gene-level CTD reference coverage will be examined to characterize differences in research representation.
These measures will be used to contextualize the primary findings and evaluate potential research-attention effects. Any statistical adjustment for research coverage will depend on the availability and suitability of the corresponding variables.
Consequently, observed associations will be interpreted as relationships between experimental bioactivity characterization and curated literature representation, rather than evidence that biological activity independently determines whether a relationship is studied, published, or curated.

5.4 Levels of cross-database compatibility
To distinguish direct biological correspondence from broader database overlap, chemical–gene matches will be classified into three levels:
Strict compatibility: ToxCast and CTD records correspond to the same standardized chemical and human gene, and the CTD interaction category and biological annotation establish a sufficiently specific and scientifically defensible relationship comparable to the gene-level relationship evaluated by ToxCast. Only strict matches will contribute to the primary CTD representation outcome.
Related compatibility: ToxCast and CTD records correspond to the same standardized chemical and human gene, but the CTD record describes a broader, indirect, or otherwise related biological context rather than the same sufficiently specific gene-level relationship. These records will be retained for sensitivity analyses and descriptive reporting but will not qualify as positive outcomes in the primary analysis.
Identifier-only correspondence: Chemical and gene identifiers can be matched, but the available CTD interaction categories or biological annotations do not establish a sufficiently defensible biological relationship comparable to the ToxCast measurement. These records will be documented but excluded from the primary biological compatibility analysis and sensitivity analyses.


The matching criteria will be established before examining the association between ToxCast activity and CTD representation. Each classification will retain its supporting identifiers and annotation evidence to allow independent review.
The study will quantify the number and proportion of chemical–gene pairs meeting each compatibility level. The feasibility of the primary analysis will be evaluated using the number of strict matches, the distribution of represented and unrepresented pairs, and the coverage of chemicals and genes.
If strict compatibility produces insufficient outcome variation or inadequate coverage for the planned statistical analysis, the primary analytical design will be reconsidered rather than automatically relaxing the compatibility criteria.


6. Pair-level dataset construction
After chemical identity resolution, assay eligibility review, activity characterization, and CTD compatibility review, a single pair-level analysis dataset will be constructed.
Each row will represent one unique eligible chemical–gene–relationship observation. A chemical–gene pair may contribute multiple rows when more than one predefined relationship category is supported by eligible assay measurements. These observations will be retained separately because their activity measures and CTD outcomes refer to different biological relationships.


The dataset will contain:












Variable
Definition
DSSTox identifier
Verified chemical identifier
Human NCBI Gene ID
Verified human gene identifier
Relationship category
Predefined biological relationship category
Compatible assay endpoints
Endpoints eligible for that relationship
Eligible assay families
Distinct represented families
Family-balanced activity proportion
Primary activity measure
Evaluable endpoint count
Number contributing to the score
Cytotoxicity classification
Documented assessment
CTD representation
Binary outcome for the same relationship category
CTD interaction-action category
Exact compatible action category
CTD reference count
Descriptive reference count
Chemical-level mean activity
Mean across eligible observations for that chemical
Within-chemical activity deviation
Observation activity minus chemical mean
Source-data version
Version and retrieval information

The primary analysis dataset will contain one record per eligible chemical–gene–relationship observation that satisfies the predefined chemical identity, ToxCast assay eligibility, and assay-class compatibility requirements.
Inclusion will not require an observed CTD record. Observations with no identified compatible CTD record will remain in the dataset and will be coded as (Y_{cgr}=0).
Observations that fail the chemical identity, assay eligibility, or assay-class compatibility requirements may be retained in separate source-level or descriptive datasets but will not enter the primary regression dataset.
Duplicate assay records, duplicate chemical source records, and multiple CTD references will not create duplicate primary observations. However, separate relationship categories supported by the same chemical–gene pair will be retained as distinct observations and identified using a shared chemical–gene pair identifier.
The dataset will therefore retain both the unique observation identifier and the underlying chemical–gene pair identifier. This will allow repeated observations of the same pair to be identified and appropriately accounted for in the statistical analysis.
The complete assay-level and CTD-level source records will be retained separately to allow every relationship-level observation to be traced back to its source evidence.



7. Primary statistical analysis
7.1 Primary research hypothesis
Among eligible chemical–gene–relationship observations, a higher family-balanced ToxCast activity proportion will be associated with greater odds of a compatible curated CTD interaction being represented, after accounting for measured assay opportunity and repeated observations across chemicals and genes.

7.2 Primary Statistical model
Because the primary analytical dataset may contain repeated relationship-category observations for the same chemical–gene pair, the primary statistical model will account for the crossed structure of chemicals and genes and, where necessary, repeated observations within chemical–gene pairs.
The pre-specified primary candidate model will be a cross-classified mixed-effects logistic regression. The model will include chemical- and gene-level random intercepts, a within-chemical activity component, a between-chemical activity component, and measured assay-opportunity covariates.
The provisional model is:
[
\operatorname{logit}[P(Y_{cgr}=1)] =
\beta_0
+\beta_W(A_{cgr}-\bar A_c)
+\beta_B\bar A_c
+\beta_N\log(1+N_{cgr})
+\beta_F F_{cgr}
+\gamma_r
+u_c+v_g
]
where:
(Y_{cgr}) is the binary CTD representation outcome for chemical (c), gene (g), and relationship category (r).
(A_{cgr}) is the family-balanced activity proportion for that observation.
(\bar A_c) is the mean activity proportion across eligible relationship observations for chemical (c).
(A_{cgr}-\bar A_c) is the within-chemical activity component.
(\bar A_c) is the between-chemical activity component.
(N_{cgr}) is the number of evaluable eligible assay endpoints contributing to the activity calculation.
(F_{cgr}) is the number of eligible assay families represented for that observation.
(\gamma_r) represents relationship-category effects, if supported by the number and distribution of eligible observations.
(u_c) is the chemical-specific random intercept.
(v_g) is the gene-specific random intercept.
(\beta_0,\beta_W,\beta_B,\beta_N,\beta_F) are fixed-effect coefficients.
The chemical and gene random intercepts will be modeled as normally distributed random effects with mean zero and separately estimated variances, subject to model feasibility and diagnostic evaluation.
If multiple relationship-category observations occur for the same chemical–gene pair, the feasibility assessment will determine whether an additional chemical–gene pair random intercept is required to account for their shared dependence. If this additional grouping term is necessary and estimable, the model will include a pair-specific random intercept. If the data do not contain repeated observations for individual pairs, or if the additional term is not supported by the observed structure, it will not be included automatically.
The within-chemical coefficient (\beta_W) will be the primary coefficient of interest. It estimates the association between a chemical–gene–relationship observation's activity score relative to that chemical's average and the odds of compatible CTD representation, conditional on the other model terms.
The between-chemical coefficient (\beta_B) will be reported separately. It represents the association between a chemical's average activity level and CTD representation across chemicals. The within-chemical and between-chemical coefficients will not be interpreted as interchangeable effects.
Relationship-category effects will account for systematic differences in CTD representation across the predefined biological relationship categories, if the available data support their estimation. These effects will not be interpreted as evidence that one relationship category is intrinsically more biologically important than another.
The endpoint-count and assay-family terms will account for measured differences in experimental opportunity. Their distributions, potential collinearity, and relationship to the activity measure will be examined before interpreting the adjusted activity association.
The primary adjusted odds ratio will be reported for a 0.10 absolute increase in the within-chemical activity component:
[
OR_{0.10}=\exp(0.10\beta_W)
]
The estimate will be accompanied by a 95% confidence interval. The 0.10 increment will be used because the family-balanced activity proportion ranges from zero to one and this increment provides an interpretable unit of change.
The gene-level random intercept will account for baseline differences in CTD representation among genes, but it will not be interpreted as completely controlling for gene-specific research attention, publication bias, or curation differences. These limitations will be considered separately in the interpretation and sensitivity analyses.
The model will estimate an observational association, not a causal effect. A positive association will not establish that experimental activity causes a chemical–gene relationship to be studied or curated.
The model described above is the pre-specified candidate specification. Its final structure will be confirmed through the association-blind feasibility assessment in Section 7.6. Any necessary modification will be documented and justified by the observed dependence structure, data coverage, and model diagnostics rather than by the direction or statistical significance of the primary association.


7.3 Model feasibility and diagnostics
The primary model will not be assumed to be estimable merely because the dataset contains many total observations.
Before fitting the primary association model, the following characteristics will be evaluated:
Number of unique chemicals.
Number of unique human genes.
Number of unique chemical–gene pairs.
Number of unique chemical–gene–relationship observations.
Number of pairs represented by multiple relationship categories.
Number of observations with CTD representation and nonrepresentation.
Number of chemicals with variation in CTD representation.
Number of genes represented across multiple chemicals.
Variation in ToxCast activity within chemicals.
Distribution of assay opportunity across observations.
Missingness and potential collinearity among predictors.
Distribution of observations across relationship categories.
Sample size and informative-strata assessment
The feasibility assessment will quantify the number of informative chemicals, defined as chemicals exhibiting both (Y_{cgr}=1) and (Y_{cgr}=0) across their eligible observations. The number of informative genes will also be reported.
The number of informative chemical–gene pairs will be evaluated separately, particularly when multiple relationship categories are represented for the same pair.
No single threshold for the number or proportion of informative chemicals, genes, or pairs will independently determine model suitability. The assessment will consider outcome variation, predictor distributions, the number of independent chemical and gene groups, repeated pair observations, convergence, and the effective information available for estimating the primary association.
If the proposed cross-classified mixed-effects model cannot be estimated reliably or produces uninformative uncertainty, the study will reconsider its inferential scope and may proceed with a descriptive or exploratory analysis rather than force an unstable primary model.
Assay-opportunity dependence diagnostics
The study will evaluate the relationship between (A_{cgr}) and assay-opportunity measures (N_{cgr}) and (F_{cgr}). Spearman correlations will be calculated, and the distributions of endpoint counts and assay-family counts will be compared between CTD-represented and nonrepresented observations.
Potential collinearity between endpoint count and assay-family count will be examined before retaining both variables in the final model.
Repeated-observation dependence diagnostics
The number and distribution of chemical–gene pairs contributing multiple relationship-category observations will be quantified. The analysis will evaluate whether observations from the same pair exhibit sufficient repeated structure to warrant an additional pair-level random intercept.
The final dependence structure will be selected according to the actual data structure and model feasibility, not according to which specification produces a more favorable association.
Comparable assay-universe sensitivity analysis
To evaluate whether the estimated association is an artifact of unequal assay coverage, the activity measure will be recalculated within a restricted, standardized subset of core assay families shared across a sufficiently broad portion of the eligible observations. The primary model will then be re-estimated within this restricted assay universe, provided that the restriction preserves sufficient outcome and predictor variation.
The analysis will also examine model convergence, separation, random-effect estimation, influential observations, and sensitivity to highly represented chemicals or genes.
Chemical strata with no informative variation will be identified. The number of informative chemicals will be reported separately from the total number of chemicals.
If the model is unstable, the research mentor and student will reassess the model specification before interpreting results. A simpler model may be reported as a descriptive or exploratory analysis, but it will not be presented as an adequately adjusted primary result if it cannot account for the principal sources of dependence.


7.4 Gene research attention
Gene research attention may influence the probability that a chemical–gene relationship appears in CTD.
The primary model will address baseline differences among genes through the gene-level random intercept.
An independent gene research-attention measure may be evaluated as a secondary covariate if a reproducible and sufficiently independent measure can be established.
Publication counts will not automatically be considered independent of CTD simply because they are obtained from PubMed. CTD is itself based on curated scientific literature, and overlapping publications could create circularity.
If a suitable independent attention measure is unavailable, the study will not force a publication-count variable into the primary model. Research attention will instead be discussed as a potential source of residual bias and examined descriptively where defensible.
7.5 Statistical uncertainty
The primary analysis will report:
Adjusted odds ratio.
95% confidence interval.
Number of unique chemical–gene pairs.
Number of unique chemicals and genes.
Number of informative chemical strata.
Model convergence and relevant diagnostic results.
The analysis will account for repeated gene observations through the gene-level random effect. Additional cluster-based or resampling approaches will be evaluated if the observed data structure and software implementation support them.
The statistical significance threshold and primary effect measure will be specified before examining the primary results.
The study will interpret the effect estimate and its uncertainty rather than relying exclusively on a p-value.

7.6 Association-blind feasibility assessment
Before estimating the primary association between ToxCast activity and CTD representation, the preliminary dataset will be evaluated for chemical identity coverage, assay eligibility, biological compatibility, outcome variation, repeated-observation structure, and statistical feasibility.
This assessment will be conducted without using the direction, magnitude, or statistical significance of the primary activity–representation association to alter the predefined eligibility criteria or select a more favorable model.
The cross-classified mixed-effects logistic regression described in Section 7.2 will remain the pre-specified primary model candidate. Its suitability will be assessed using:
The number and distribution of eligible observations.
The availability of within-chemical and within-gene variation.
The number of repeated relationship-category observations per chemical–gene pair.
The distribution of CTD-represented and nonrepresented observations.
The availability of sufficient assay-opportunity information.
Model convergence and random-effect estimation.
The informativeness of the resulting uncertainty estimates.
If the relationship-specific analytical unit results in repeated observations for the same chemical–gene pair, the analysis will evaluate whether an additional pair-level grouping term or another appropriate dependence structure is required.
The feasibility assessment will also establish whether relationship-category effects can be estimated reliably and whether the proposed assay-opportunity covariates provide sufficiently distinct information to be retained together.
If the proposed model cannot be estimated reliably, the study will report the limitation and narrow its inferential claims rather than relax biological compatibility requirements or select a model based on favorable results.
Any changes to the pre-specified candidate model will be documented with their methodological justification before interpreting the primary association estimate.



8. Sensitivity and robustness analyses
The study will use pre-specified sensitivity analyses to evaluate whether its findings depend on particular analytical choices.
8.1 Alternative activity definitions
The primary family-balanced activity proportion will be compared with:
Endpoint-weighted activity proportion.
A lenient any-qualifying-positive definition.
A stricter activity definition requiring stronger evidence across assay families, if the assay inventory supports it.
Alternative treatments of inconclusive results.
The purpose is to determine whether the primary association is sensitive to the way experimental activity is summarized.
8.2 Cytotoxicity sensitivity analysis
The primary activity characterization will incorporate chemical-specific cytotoxicity information only if the selected invitroDB release and its associated official EPA documentation provide sufficiently reliable cytotoxicity-burst estimates and annotations that can be linked to the relevant chemical–assay observations.
If the required information is available and can be applied according to documented EPA procedures, the primary analysis will use the predefined cytotoxicity-informed activity classification. A broader activity definition that does not apply the same cytotoxicity exclusion will be evaluated as a sensitivity analysis.
If the required cytotoxicity information is unavailable or cannot be linked reliably to the assay observations, the primary activity measure will be explicitly described as unfiltered with respect to cytotoxicity. In that situation, the study will not claim to have excluded cytotoxicity-associated responses. The limitation will be reported, and the interpretation of the resulting activity measure will reflect the possibility that some observed responses may be associated with generalized cellular effects.
The availability and treatment of cytotoxicity information will be determined before examining the primary CTD association results. The absence of cytotoxicity annotations will not be interpreted as evidence that an observed response is independent of cytotoxicity.


8.3 CTD interaction compatibility
The primary analysis will use the narrow, pre-specified compatible interaction subset.
A broader CTD interaction definition may be examined separately to determine whether conclusions depend on the compatibility rules.
The broader definition will not be treated as equally biologically specific.
8.4 Chemical identity sensitivity
The primary analysis will use Tier 1 chemicals.
A separate analysis may include Tier 2 substances if their identity evidence is sufficient and the inclusion rules are documented.
Tier 3 materials will not be added to the primary analysis simply to increase sample size.
8.5 Model specification sensitivity
The primary mixed-effects model will be compared with an alternative model specification where supported by the data.
Potential alternatives include a conditional logistic model stratified by chemical with gene-aware inference, or a cross-classified mixed-effects model with both chemical and gene random intercepts.
The choice of alternative will be guided by the estimand, data structure, model diagnostics, and mentor review.
The analysis will not select the model producing the most favorable association.

9. Computational, biological, and statistical validation
The study will implement a structured validation framework to evaluate the computational integrity, biological annotation quality, and statistical reliability of the integrated ToxCast–CTD analysis.
Validation procedures will distinguish between computational correctness, biological annotation validity, and statistical robustness. Successful computational processing will not be interpreted as evidence that all underlying biological annotations or curated relationships are accurate.
9.1 Computational validation
The ToxCast and CTD data-processing workflows will undergo independent computational checks to verify the accuracy and reproducibility of data retrieval, identifier standardization, record filtering, and database integration.
ToxCast processing will be evaluated using independently documented assay examples and reference chemicals where suitable positive and negative examples are available. Checks will assess whether the pipeline correctly retrieves chemical and assay identifiers, applies the specified assay eligibility criteria, interprets official activity calls, and incorporates relevant quality-control and cytotoxicity information.
CTD processing will be evaluated using a preselected set of chemical–gene records with documented source identifiers. The matching procedure will be checked for accurate chemical and gene identifier cross-referencing, preservation of interaction-action categories and organism annotations, and correct application of the selected CTD release and filtering criteria.
Additional computational checks will examine duplicate records, unmatched identifiers, unexpected record loss, and discrepancies between source and processed record counts. Where possible, selected processing steps will be independently reproduced to verify that identical inputs and predefined procedures generate consistent outputs.
These checks will establish whether the computational workflow correctly implements the specified data-processing procedures. They will not establish the biological accuracy or completeness of the underlying database annotations.
9.2 Biological annotation validation
Assay-to-gene mappings and CTD interaction classifications will be evaluated for biological specificity and compatibility with the intended chemical–gene analysis.
For ToxCast, selected assay annotations will be reviewed against available target descriptions, assay documentation, and biological measurement characteristics. The review will assess whether the intended assay target supports a defensible human gene-level interpretation and whether broader pathway-level or nonspecific measurements have been appropriately excluded from the primary analysis.
For CTD, selected chemical–gene records will be examined to confirm that the curated interaction category, organism annotation, and chemical and gene identifiers satisfy the study's predefined compatibility criteria.
Ambiguous mappings and classifications that cannot be supported by the available documentation will be flagged or excluded according to the predefined eligibility rules.
This process will evaluate the scientific defensibility of the study's database annotations rather than assume that either database provides a complete or error-free representation of biological relationships.
9.3 ER/AR pathway case studies
EPA estrogen receptor (ER) and androgen receptor (AR) pathway data may be used for targeted biological case studies to provide additional context for interpreting the integrated analysis.
Where the required pathway scores, assay information, and independently documented reference chemicals are available, the study will examine whether the observed pathway-level patterns are consistent with established reference expectations.
The CTD representation of ESR1- and AR-related chemical–gene records may also be examined descriptively to illustrate how receptor-related activity is represented within the curated literature database.
These case studies will serve as supplementary biological plausibility checks and will not be treated as independent validation of the primary CTD association. Because CTD representation is the outcome under investigation, agreement between the case studies and CTD records will not independently establish the validity of the primary findings.
9.4 Statistical validation and robustness
The primary statistical model will be evaluated for appropriate specification, underlying assumptions, and uncertainty estimation.
Model diagnostics will examine the suitability of the selected outcome distribution and link function, potential influential observations, and relevant sources of dependence among chemical–gene observations.
Where appropriate, the analysis will account for the crossed structure of the data, in which individual chemicals and genes may each contribute multiple observations. The suitability of clustered uncertainty estimates or alternative model specifications will be evaluated according to the final statistical design.
Sensitivity analyses will examine whether the primary findings remain consistent under alternative ToxCast activity definitions, endpoint-weighting approaches, cytotoxicity filters, and assay-family redundancy adjustments.
Effect estimates, confidence intervals, and relevant model diagnostics will be reported to distinguish the magnitude and uncertainty of observed associations from statistical significance alone.
A restricted permutation test will be considered only if a defensible exchangeability structure can be established.
The permutation design must specify which activity labels can be exchanged while preserving the relevant chemical, gene, and assay-opportunity structure. The study will assess whether sufficient valid permutations are possible and whether the procedure preserves the relevant data margins.
A simple unrestricted shuffle of activity labels will not be used because it could destroy the crossed chemical–gene structure and produce an invalid null distribution.
If a valid constrained permutation procedure cannot be implemented, it will be omitted. The primary regression, model diagnostics, and sensitivity analyses will remain the main inferential framework.
9.5 Interpretation of validation results
The three validation components will be interpreted separately:
Computational validation will assess the accuracy and reproducibility of data processing and database integration.
Biological annotation validation will assess the specificity and defensibility of assay-to-gene mappings and CTD record classifications.
Statistical validation will assess the appropriateness, robustness, and uncertainty of the primary statistical findings.
Agreement across these validation components will strengthen confidence in the study's analytical conclusions. However, none will independently establish biological causality or confirm that CTD captures all relevant chemical–gene relationships.

10. Manual quality-control audit
A pre-specified sample of chemical identity matches, assay-to-gene mappings, and CTD chemical–gene classifications will undergo manual quality-control review.
The sample will be selected using a documented sampling procedure before examining whether individual records support the primary hypothesis. Sampling will aim to include relevant variation in chemical identity matches, assay types, target annotations, and CTD matching outcomes.
The audit will evaluate:
Agreement between source chemical identities and DSSTox chemical identities.
Correctness of chemical identifier cross-references and standardized gene identifiers.
Specificity and accuracy of assay target annotations.
Whether each assay supports the intended gene-level interpretation.
Whether assay eligibility and quality-control classifications are consistent with the predefined criteria.
Whether CTD interaction categories, organism annotations, and chemical–gene identifiers satisfy the study's compatibility requirements.
The student and research mentor may independently review selected records using the same predefined review criteria and available source documentation.
Disagreements will be documented, investigated, and resolved through review of the relevant source records and annotation evidence. Where appropriate, inter-reviewer agreement will be quantified using raw percentage agreement and Cohen's kappa for categorical classifications. Confidence intervals will be reported where sample sizes permit.
The audit will also document unresolved mapping ambiguities, incorrect identifier matches, and classification discrepancies. Identified errors will be corrected according to documented procedures, and affected records will be reprocessed when necessary.
The audit findings will be used to characterize the reliability and limitations of the integrated dataset rather than assume that database annotations are error-free.
The sampling procedure, review criteria, identified discrepancies, and resulting corrections will be documented to support reproducibility.

11. Feasibility assessment and analysis decision rules
A gene-level feasibility audit will be completed before the primary statistical analysis.
The audit will quantify:
Tier 1 chemicals with at least one eligible gene-specific ToxCast assay.
Unique eligible human genes.
Unique chemical–gene pairs.
Distribution of assay opportunity across pairs.
Active, inactive, mixed, and indeterminate descriptive classifications.
CTD representation and nonrepresentation counts.
Number of chemicals with informative outcome variation.
Number of genes appearing across multiple chemicals.
Number of pairs remaining after CTD compatibility filtering.
Model stability under preliminary outcome-blind feasibility checks.
Statistical feasibility will be evaluated using the actual observed data structure and, where appropriate, simulation-based assessments of model stability and detectable effect sizes. These assessments will account for the number of unique chemicals, genes, chemical–gene pairs, and chemical–gene–relationship observations; the distribution of CTD outcomes; repeated observations within chemical–gene pairs; and variation in assay opportunity.
The feasibility assessment will determine whether the proposed relationship-specific analytical unit can be supported by a sufficiently large and biologically defensible set of observations. It will also evaluate whether the crossed chemical and gene structure, and any repeated pair-level observations, can be represented adequately in the proposed statistical model.
The study will proceed with the proposed primary inferential analysis only if:
Chemical identities are sufficiently reliable.
Assay annotations support meaningful human gene-level comparisons.
The assay-to-CTD compatibility crosswalk is scientifically defensible.
Sufficient observations remain after applying strict compatibility requirements.
There is adequate variation in the primary outcome and explanatory variable.
Repeated observations can be appropriately accounted for.
The statistical model can be estimated without serious instability.
The resulting uncertainty is informative enough to support a scientifically useful conclusion.
If these conditions are not met, the study will be narrowed or reframed as a descriptive evidence-coverage analysis. Methodological criteria will not be relaxed after observing which choices produce the most favorable result.


12. Data analysis and reporting
The final report will include a transparent population funnel documenting the number of records retained and excluded at each stage.
The primary results will include:
Chemical identity and mapping statistics.
Number of eligible chemicals and human genes.
Number of unique chemical–gene pairs.
Assay opportunity and activity distributions.
CTD representation proportions.
Primary adjusted association estimate and 95% confidence interval.
Model diagnostics and informative sample sizes.
Results of the pre-specified sensitivity analyses.
Mapping audit results.
Descriptive results will distinguish observed experimental activity from curated literature representation.
The discussion will consider alternative explanations for observed concordance or nonconcordance, including differences in assay coverage, biological measurement, publication attention, chemical identity, and CTD curation.
A statistically significant association will not be interpreted as proof that ToxCast activity causes a biological effect in humans. A nonsignificant association will not be interpreted as proof that the databases contain no useful relationship.
The conclusions will remain limited to the selected chemical population, assay universe, CTD release, and matching criteria.

13. Reproducibility and research integrity
The study will maintain a version-controlled repository containing:
Source-data names, releases, retrieval dates, and checksums.
Chemical identity crosswalks.
Assay eligibility and annotation decisions.
Cytotoxicity and quality-control procedures.
CTD compatibility crosswalk.
Pair-level dataset construction scripts.
Statistical model code and diagnostics.
Sensitivity analysis scripts.
Random seeds for stochastic procedures.
Figures, tables, and data dictionaries.
All exclusions, changes to the analysis plan, and methodological decisions will be documented.
The student researcher will retain responsibility for understanding, verifying, and explaining every analytical step. Research mentorship and any permitted computational support (see docs/AI_USAGE.md) will be acknowledged in accordance with competition requirements.

