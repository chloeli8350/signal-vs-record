# Chemical Identity Classification Rules

## 1. Purpose

This protocol defines a reproducible classification framework for assigning FDA-listed food-use chemical records to DSSTox identity-confidence tiers. Classification is based on CAS validity, chemical identity matching, name agreement, and evidence of material composition.

The tiers describe confidence in chemical identity mapping and suitability for chemical-level analysis. They do not indicate toxicity, safety, or regulatory approval.

## 2. Tier Definitions

### Tier 1 — High-Confidence Chemical Identity

A record is assigned Tier 1 when all of the following criteria are satisfied:

1. The FDA CAS number passes CAS checksum validation.
2. The CAS number maps to exactly one DSSTox substance.
3. The FDA-listed substance name exactly matches the DSSTox preferred name or matches a documented FDA alias.
4. Available identity information does not indicate that the FDA record represents a mixture, botanical extract, polymer, enzyme preparation, or other material of unresolved composition.
5. No unresolved qualification prevents the record from being treated as a single defined chemical.

SMILES, molecular formula, and DSSTox QC Level are recorded as supporting evidence but are not independent requirements for Tier 1. Missing structural information does not automatically disqualify a record.

### Tier 2 — Provisionally Supported Identity

*(Amended 2026-11-23; see docs/decision_log.md. Previous version defined Tier 2 by salt, hydrate or isomer qualifications.)*

A record is assigned Tier 2 when all of the following criteria are satisfied:

1. The FDA CAS number passes CAS checksum validation.
2. The CAS number maps to exactly one DSSTox substance.
3. The record is not a mixture or complex material under Tier 3 rules 4 and 5.
4. The identity mapping is only provisionally supported, meaning one of the following, as labelled in the `identity_status` field of `dsstox_integrated_master.csv`:
   - `PROVISIONAL_FORMAT_MATCH`: the match holds only after formatting normalization.
   - `FDA_ALIAS_SUPPORTED`: the identity rests on an FDA alternate name found in another FDA source record.

Precedence: a record with one of these two statuses is Tier 2 even if it would otherwise meet Tier 1 criterion 3 through a documented FDA alias.

The supporting evidence must be recorded in `ambiguity_note` (column not yet implemented in the classified dataset; see decision log 2026-11-23).

Tier 2 records are retained for secondary or sensitivity analyses but are distinguished from Tier 1 records in the primary chemical–gene analysis.

Salt, hydrate and isomer distinctions do not define a tier. They are recorded as qualifier flags (Section 5). Salts, hydrates and isomers keep their own DTXSIDs and are never merged with a parent compound.

### Tier 3 — Unresolved or Unsuitable Chemical Identity

A record is assigned Tier 3 if any of the following conditions apply:

1. The FDA CAS number is missing, invalid, or an FDA-specific placeholder.
2. No reliable DSSTox match is available.
3. Multiple possible DSSTox identities remain unresolved.
4. The FDA-listed substance is explicitly identified as a mixture or mixture of isomers.
5. The substance is an extract, polymer, copolymer, enzyme preparation, or material of unresolved composition.
         Records whose FDA-listed substance names explicitly contain the term "extract" are classified as Tier 3 because the listed material is treated as an extract rather than an established single defined chemical. This is a conservative name-based classification rule and does not imply that every extract has unknown composition or is inherently unsafe.
6. The FDA-listed name does not match the DSSTox preferred name or any documented FDA alias, leaving the identity mapping insufficiently supported.
7. Available identity evidence is insufficient to establish a reliable chemical-level mapping.

Tier 3 records are excluded from the primary chemical–gene analysis.

## 3. Supporting Structural Evidence

SMILES and molecular formula are retained as supporting structural evidence. Neither independently determines tier assignment.

Structural information is categorized as follows:

| SMILES | Molecular Formula | Evidence Classification |
|---|---|---|
| Present | Present | Both structural identifiers available |
| Present | Missing | SMILES available; formula missing |
| Missing | Present | Formula available; SMILES missing |
| Missing | Missing | Both structural identifiers missing |

A molecular formula does not uniquely establish chemical structure because different compounds can share a formula. A SMILES string represents a particular structure but does not establish that an FDA-listed material has a single, fully characterized composition.

Missing SMILES or molecular formula does not automatically lower a record's tier.

## 4. DSSTox Quality Evidence

DSSTox QC Level is retained as supporting database-quality evidence.

QC Level is not equivalent to the project's identity tiers and must not independently determine Tier 1, Tier 2, or Tier 3 classification.

## 5. Keyword-Based Material Classification

Predefined keyword patterns are used to identify potentially complex or qualified materials.

Separate classification flags must be maintained for:

- Explicit mixtures and mixtures of isomers
- Botanical extracts
- Polymers and copolymers
- Enzyme preparations
- Oils
- Resins
- Salt qualifiers
- Hydrate qualifiers
- Isomer qualifiers

Keyword patterns must be predefined, documented, and applied consistently. Broad terms such as `oil` and `resin` must not automatically trigger Tier 3 without a justified classification rule.

Oils (justified rule, added 2026-11-23): a record whose FDA-listed name contains the word "oil" is assigned Tier 3 under Tier 3 rule 5, because a named oil is a mixture of variable or unresolved composition (UVCB), not a single defined chemical. Applied as the whole word `oil`, case-insensitive, on `canonical_name` (162 records, all Tier 3).

Keyword flags must be retained as evidence. Their effects on tier assignment must be explicitly defined before classification.

Salt, hydrate and isomer qualifier flags are evidence only and do not by themselves change a record's tier (amended 2026-11-23). An explicitly named mixture of isomers is still Tier 3 under Tier 3 rule 4.

No case-by-case manual overrides are permitted.

## 6. Required Classification Output

The classified FDA–DSSTox dataset must preserve all original source and identity-matching fields and include the following additional columns:

| Column | Description |
|---|---|
| `tier` | Assigned identity-confidence tier: Tier 1, Tier 2, or Tier 3 |
| `evidence` | Semicolon-separated record of identity and supporting evidence used for classification |
| `ambiguity_note` | Specific qualification, unresolved identity issue, or reason for Tier 2 or Tier 3 assignment |

All records must receive exactly one tier assignment. Classification must follow a deterministic priority order based on the predefined rules.

## 7. Analytical Use and Interpretation

- Tier 1 records constitute the primary high-confidence chemical identity dataset.
- Tier 2 records are retained for secondary and sensitivity analyses.
- Tier 3 records are excluded from primary chemical-level analyses.

The tiers describe confidence and specificity of chemical identity mapping. They do not establish biological activity, human toxicity, or safety.

Missing structural or toxicological evidence must not be interpreted as evidence of safety.

The classification procedure must be deterministic, reproducible, and based on predefined rules rather than case-by-case judgment.