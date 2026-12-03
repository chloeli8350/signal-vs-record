"""Build the two-column conference-format paper (DOCX, then PDF via LibreOffice).

Usage (from the repository root):
    python3 paper/conference/build_conference_paper.py
Needs python-docx and LibreOffice (soffice). Figures are read from paper/conference/figures/ or, if absent there, figures/.
Every number in the text comes from paper/manuscript.md / results/*.csv; this script only
lays the text out. Output: paper/conference/signal_vs_record_conference.docx and .pdf
"""
import re, subprocess, pathlib
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = pathlib.Path(__file__).resolve().parent
FIG = HERE / "figures"
FONT = "Times New Roman"
BODY_PT = 9.5
COL_W = 3.375  # inches: (8.5 - 2*0.75 - 0.25) / 2

doc = Document()
st = doc.styles["Normal"]
st.font.name = FONT
st.font.size = Pt(BODY_PT)
st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
st.paragraph_format.space_after = Pt(3)
st.paragraph_format.space_before = Pt(0)
st.paragraph_format.line_spacing = 1.0

sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = Inches(0.75)
sec.top_margin, sec.bottom_margin = Inches(0.8), Inches(0.8)


def set_cols(section, n):
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:cols")):
        sectPr.remove(old)
    cols = OxmlElement("w:cols")
    cols.set(qn("w:num"), str(n))
    cols.set(qn("w:space"), "360")  # 0.25 in
    sectPr.append(cols)


def begin_cols(n):
    doc.add_section(WD_SECTION.CONTINUOUS)
    set_cols(doc.sections[-1], n)
    # the paragraph that carries the previous section break: make it invisible
    p = doc.paragraphs[-1]
    if not p.text:
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(1)
        r = p.add_run("")
        r.font.size = Pt(1)


TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|\^.+?\^|~.+?~)")


def runs(p, text, size=None, bold=None, italic=None):
    for part in TOKEN.split(text):
        if not part:
            continue
        b, i, sup, sub = bold, italic, False, False
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*"):
            part, i = part[1:-1], True
        elif part.startswith("^") and part.endswith("^"):
            part, sup = part[1:-1], True
        elif part.startswith("~") and part.endswith("~"):
            part, sub = part[1:-1], True
        r = p.add_run(part)
        r.font.name = FONT
        r._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
        if size:
            r.font.size = Pt(size)
        if b:
            r.bold = True
        if i:
            r.italic = True
        if sup:
            r.font.superscript = True
        if sub:
            r.font.subscript = True
    return p


def para(text, align="j", size=None, after=3, before=0, indent=None, keep=False, first=None, italic=None, bold=None):
    end_span()
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = {"j": WD_ALIGN_PARAGRAPH.JUSTIFY, "l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER}[align]
    pf.space_after, pf.space_before = Pt(after), Pt(before)
    if indent is not None:
        pf.left_indent = Inches(indent)
    if first is not None:
        pf.first_line_indent = Inches(first)
    pf.keep_with_next = keep
    pf.widow_control = True
    runs(p, text, size=size, italic=italic, bold=bold)
    return p


def h1(text):
    return para(text.upper(), align="l", size=9.5, bold=True, before=7, after=3, keep=True)


def h2(text):
    return para(text, align="l", size=9.5, bold=True, italic=True, before=4, after=2, keep=True)


def body(text):
    return para(text, first=0.15)


def body0(text):
    return para(text)


def bullets(items):
    for it in items:
        para(it, indent=0.18, first=-0.14, after=1.5)


def cell_border(cell, **kw):
    tcPr = cell._tc.get_or_add_tcPr()
    b = tcPr.find(qn("w:tcBorders"))
    if b is None:
        b = OxmlElement("w:tcBorders")
        tcPr.append(b)
    for edge, val in kw.items():
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), val[0])
        e.set(qn("w:sz"), str(val[1]))
        e.set(qn("w:color"), "000000")
        b.append(e)


def caption(label, text, above=False):
    p = para(f"**{label}** {text}", align="j", size=8, after=(2 if above else 6), before=(4 if above else 2), keep=above)
    p.paragraph_format.keep_together = True
    return p


def table(label, cap, header, rows, widths, align=None, note=None, size=7.2, bold_first_col=False, break_before=False):
    cp = caption(label, cap, above=True)
    if break_before:
        cp.paragraph_format.page_break_before = True
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    tblPr.append(lay)
    mar = OxmlElement("w:tblCellMar")
    for side, w in (("top", 12), ("bottom", 12), ("left", 40), ("right", 40)):
        m = OxmlElement(f"w:{side}")
        m.set(qn("w:w"), str(w))
        m.set(qn("w:type"), "dxa")
        mar.append(m)
    tblPr.append(mar)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(sum(widths) * 1440)))
    tw.set(qn("w:type"), "dxa")
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tblPr.append(tw)
    for ci, w in enumerate(widths):
        t.columns[ci].width = Inches(w)
    align = align or ["l"] * len(header)
    for ri, row in enumerate([header] + rows):
        tr = t.rows[ri]
        trPr = tr._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if ri == 0:
            th = OxmlElement("w:tblHeader")
            trPr.append(th)
        if ri > 0 and len(row) > 2 and all(v == "" for v in row[1:]) and str(row[0]).startswith("**"):
            mc = tr.cells[0].merge(tr.cells[-1])
            p0 = mc.paragraphs[0]
            p0.paragraph_format.space_after = Pt(0)
            p0.paragraph_format.keep_with_next = True
            runs(p0, str(row[0]), size=size)
            for extra in mc.paragraphs[1:]:
                extra._element.getparent().remove(extra._element)
            continue
        for ci, val in enumerate(row):
            c = tr.cells[ci]
            c.width = Inches(widths[ci])
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = ri < len(rows)
            p.paragraph_format.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}[align[ci]]
            runs(p, str(val), size=size, bold=(True if ri == 0 or (bold_first_col and ci == 0) else None))
            if ri == 0:
                cell_border(c, top=("single", 8), bottom=("single", 4))
            if ri == len(rows):
                cell_border(c, bottom=("single", 8))
    if note:
        para(note, size=7.5, after=6, before=2)
    else:
        para("", size=2, after=4)
    return t


def figure(label, cap, fname, width):
    p = doc.add_paragraph()
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / fname if (FIG / fname).exists() else HERE.parent.parent / "figures" / fname), width=Inches(width))
    caption(label, cap)


_SPAN = {"open": False, "inside": False}


def end_span():
    if _SPAN["open"] and not _SPAN["inside"]:
        begin_cols(2)
        _SPAN["open"] = False


def span(fn):
    # consecutive full-width blocks share one single-column section (no empty 2-column section between them)
    if not _SPAN["open"]:
        begin_cols(1)
        _SPAN["open"] = True
    _SPAN["inside"] = True
    fn()
    _SPAN["inside"] = False


# ----------------------------------------------------------------------------------------
# Title block (single column)
# ----------------------------------------------------------------------------------------
para("A Missing Record Is Not Evidence of Absence", align="c", size=17, bold=True, after=1)
para("An Attention-Adjusted Comparison of EPA ToxCast Screening Activity and Curated Records in the Comparative Toxicogenomics Database for FDA-Listed Food-Use Chemicals",
     align="c", size=11.5, italic=True, after=6)
para("**Chloe Li**^1^ and **Vivek Mav**^1^", align="c", size=11, after=1)
para("^1^Green Level High School, Cary, North Carolina, USA", align="c", size=9, after=0)
para("Code and derived data: https://github.com/chloeli8350/signal-vs-record (release v1.0; Zenodo DOI 10.5281/zenodo.24667058)",
     align="c", size=8.5, after=6)

ABSTRACT = (
    "Curated databases such as the Comparative Toxicogenomics Database (CTD) are widely used to judge whether a chemical's effect on a gene is "
    "“known,” yet for many food-use chemicals published research is sparse, so a missing record may reflect missing literature rather than absence of effect. "
    "We compared high-throughput in vitro screening (U.S. EPA ToxCast) with curated literature (CTD), chemical–gene relationship by relationship, for chemicals on three "
    "U.S. FDA food-use inventories (3,885 CAS-bearing records), and asked how much of the agreement and disagreement is explained by research attention. The 523 chemicals present in "
    "both resources (ToxCast invitroDB v4.3; CTD October 2026 release) yielded 6,115 chemical–gene–relationship observations; agreement required a CTD record of the same "
    "relationship type (binding or activity). Our main finding is an evidence-coverage gap: of 222 screening-active observations, 205 (92%) had no compatible CTD record, including 191 (86%) with no CTD record of any kind "
    "for the pair, and for 75% of those 205 a direct PubMed search found no chemical–gene co-mention in titles and abstracts, so database silence mostly tracks missing literature, not demonstrated absence of effect. "
    "Agreement beyond this gap was weak and chemical-level rather than gene-specific. At the strictest level, 6 of 104 active observations had a compatible record versus 0 of 350 "
    "not-active (risk difference 0.058, 95% CI 0.000–0.127); only three chemicals were informative, so this pre-specified level is descriptive. At the broader level the rates were "
    "17/222 versus 59/5,893 (0.067, 0.033–0.115). Within a chemical, activity was not associated with a record (OR 1.10 per 0.10 activity, 0.97–1.23); between chemicals it was "
    "(OR 1.30–1.90 in models without CTD-derived literature volume) and persisted with independent PubMed attention measures. Adding activity to attention raised chemical-held-out cross-validated AUC from 0.687 to "
    "0.730 (gain 0.043, 0.009–0.077; suggestive). We provide a ranked list of the 191 screening-active observations with no CTD record of any kind (88 of them at the strict level) as curation candidates, "
    "and a fully scripted, decision-logged pipeline."
)
para("**Abstract—**" + ABSTRACT, size=8.7, indent=0.35, after=3)
p = para("**Keywords—**toxicology; ToxCast; Comparative Toxicogenomics Database; evidence coverage; research attention; food chemicals; curation; reproducibility",
         size=8.7, indent=0.35, after=4)
para("", size=2, after=2)

begin_cols(2)

# ----------------------------------------------------------------------------------------
# 1 Introduction
# ----------------------------------------------------------------------------------------
h1("1. Introduction")
body0("Food-use chemicals are judged by two very different kinds of evidence that are rarely compared directly. The U.S. Environmental Protection Agency’s (EPA) ToxCast "
      "program uses high-throughput in vitro assays to characterize chemical interactions with biological targets (Richard et al., 2016; Filer et al., 2017). The Comparative "
      "Toxicogenomics Database (CTD) provides curated chemical–gene interaction records extracted from the published literature (Davis et al., 2025, 2026). Both are heavily "
      "used: ToxCast activity informs chemical prioritization, and CTD records feed prioritization, predictive-model training, and judgments about whether a chemical’s effect "
      "on a target is “known.”")
body("That last use motivates this study. Many food chemicals have had limited toxicological evaluation (Karmaus et al., 2016), and for them a missing database record is easily, "
     "and dangerously, read as reassurance. Research attention is also highly concentrated: a small set of well-studied genes accounts for a large share of chemical–gene "
     "literature (Arowolo and Suvorov, 2024). If the absence of a curated record mostly tracks the absence of published research, it is a poor proxy for safety, and screening "
     "data may show where evidence is most needed. A rigorous comparison of screening and curation must therefore model research attention rather than merely list it as a limitation.")
body("Earlier work has combined the two resources for other purposes. Hu et al. (2015) related ToxCast chemicals to CTD disease annotations; Oki and Edwards (2016) mined "
     "ToxCast assay targets against CTD disease data; Kosnik et al. (2019) integrated Tox21/ToxCast screening data with CTD, describing overlap and coverage for 3,237 shared "
     "chemicals and 285 genes; Kosnik and Reif (2019) and Doktorova et al. (2020) built risk-ranking and pathway-hypothesis applications on such integrations; and Karmaus et al. "
     "(2016, 2017) identified and curated food-relevant chemicals in ToxCast. None of these asked, relationship by relationship, whether a ToxCast-active chemical–gene pair "
     "is more likely to carry a compatible curated CTD record (one describing the same kind of relationship, binding or activity), or how much of any agreement is explained by how "
     "much has been published about each chemical. We found no earlier comparison of this kind for FDA-listed food-use chemicals in a limited PubMed search (27 November 2026), but we cannot exclude that one exists.")
h2("1.1 Concept, research questions and hypothesis")
body0("The concept is concordance with attention adjustment. If a chemical genuinely acts on a gene, two independent processes should register it: an assay for that gene should "
      "detect activity, and researchers studying the chemical should report the interaction, which CTD curators then record. Curation cannot record what was never published, so "
      "research attention (the volume of literature about a chemical, a gene, and the pair) is a confounder that must be measured and adjusted for before disagreement between the "
      "two evidence types can be read as biological rather than as a coverage artifact.")
body("*Research questions.* (1) Among ToxCast-active chemical–gene pairs for FDA-listed food-use chemicals, what share lacks a compatible curated CTD record, and how much of that gap "
     "is attributable to identifiable missing literature? (2) Where screening and curation do agree, is the agreement gene-specific (within chemicals) or chemical-level (between "
     "chemicals), after accounting for research attention?")
body("*Hypothesis.* The hypothesis, set out before the analyses, was that chemical–gene pairs with stronger ToxCast bioactivity have a higher probability of a compatible curated CTD record, after "
     "accounting for chemical and gene coverage. It could be evaluated only descriptively at the strictest level (Section 3.3), so the descriptive gap analysis and the exploratory "
     "attention-adjusted models carry most of what the study can say. The study is hypothesis-generating: ToxCast activity is not proof of human toxicity, and the absence of a CTD "
     "record is never evidence of safety.")
h2("1.2 Contributions")
bullets([
    "• A relationship-level benchmark of the evidence gap: 205 of 222 screening-active observations (92%) have no compatible curated record (191, or 86%, have no CTD record of any kind), and three-quarters of the 205 have no identifiable PubMed co-mention.",
    "• A relationship-level compatibility criterion: the CTD record must describe the same relationship type (binding or activity) as the assay, defined by dual human review with adjudication, rather than counting any chemical–gene co-occurrence as agreement.",
    "• A separation of within-chemical from between-chemical agreement using attention measured independently of CTD, with a dated decision log, an association-blind feasibility rule and a descriptive fallback; every later addition is labeled post hoc.",
    "• A reusable product: a ranked list of screening-active but uncurated pairs for curators, and a scripted pipeline with logged checksums and dated decisions that can be rerun as ToxCast and CTD evolve.",
])

# ----------------------------------------------------------------------------------------
# 2 Methods
# ----------------------------------------------------------------------------------------
h1("2. Methods")
h2("2.1 Design and data sources")
body0("The study is a computational observational analysis of four public resources: three U.S. FDA inventories (Substances Added to Food, formerly EAFUS; SCOGS; Color Additives; "
      "U.S. FDA, 2026; downloaded November 2026); EPA DSSTox identifiers via the FDAFOODSUBS list export (21 November 2026; Grulke et al., 2019); ToxCast invitroDB v4.3 multiple-concentration "
      "activity calls (MC5–6; U.S. EPA, 2025); and curated human chemical–gene interactions from one dated CTD release (generated 29 October 2026; Davis et al., 2025, 2026). "
      "The name, date and SHA-256 checksum of each raw file were logged (docs/data_versions.csv for the ToxCast, CTD and PubMed files; docs/data_log_raw.txt for the FDA and DSSTox files), and the 1,583 assay identifiers were verified consistent across the "
      "activity file and the annotation and target-mapping workbooks. Figure 1 summarizes the workflow.")

span(lambda: figure("Fig. 1.", "Study workflow. (A) The chemical population narrows from 3,885 FDA records to the 523 chemicals analyzed. (B) For each chemical–gene pair, ToxCast "
                    "activity (active or not) is compared with whether CTD holds a record of the same relationship type. (C) Checks include permutation, bootstrap, sensitivity and "
                    "validation analyses and a post hoc analysis with independent literature counts.", "fig0_workflow.png", 5.6))

h2("2.2 Chemical identity")
body0("FDA records were linked to DSSTox by exact CAS Registry Number; only unique, check-digit-valid matches without material flags formed the primary identity tier (Tier 1; 2,720 "
      "chemicals). Records with provisional support (Tier 2, 221) were kept as a sensitivity set; named oils or complex materials, unresolved records and records without a unique DSSTox match (Tier 3) were excluded. Tier 1 substances were linked to CTD "
      "(MeSH) identifiers by exact CAS match; unmatched chemicals were rescued by exact, case-normalized name or synonym match under rules fixed in advance (97 accepted of 133 "
      "candidates, 95 by name only and 2 confirmed by identifier; no fuzzy matching). Identity was checked in three ways: a dual-reviewer audit of 60 linked chemicals (0 errors; exact 95% CI 0–6.0%); a single-reviewer check "
      "of 50 chemicals, drawn before an identity clean-up and so not an accuracy estimate, against the live EPA CompTox Chemicals Dashboard (CAS matched for 50 of 50); and automated PubChem and Dashboard lookups for 80 chemicals (70 confirmed in "
      "PubChem; all unmatched cases were polymers, resins, oils or mixtures; all 15 in the analysis population confirmed; Dashboard CAS matched for 80 of 80 by scripted comparison; only the 50-chemical check was reviewed by a person). "
      "An AI assistant screened candidate name links, with human verification of all flagged rows and random samples of unflagged rows (Section 7). The analysis population, 523 chemicals "
      "with an accepted CTD link, at least one eligible ToxCast result and no identity exclusion, was fixed before any activity–CTD comparison.")
h2("2.3 Measuring ToxCast activity")
body0("Endpoints were classified before any CTD data were examined. Category A endpoints measure a specific, mapped human gene target (292 endpoints covering 198 genes after a "
      "two-reviewer adjudicated review; the reviewers agreed on 43 of 65 sampled endpoints, multi-category Cohen’s κ = 0.49); broader or ambiguous endpoints were excluded. Each chemical–endpoint result was assigned "
      "active, inactive-evaluable, or inconclusive; missing was never treated as inactive. The primary (strict) activity definition excluded actives near or above the chemical’s "
      "cytotoxicity-burst region; lenient and unfiltered definitions were pre-specified sensitivity analyses.")
h2("2.4 Compatible relationships (the outcome)")
body0("Each Category A assay was assigned to one of 19 assay classes, which two reviewers independently mapped to CTD relationship categories (binding or activity) as Primary "
      "(strictly compatible), Related, or excluded (18/19 agreement, κ = 0.88; the one disagreement was adjudicated against endpoint documentation, with one reviewer labeling "
      "blind). A CTD record counted as the same relationship only if its type matched the assay class’s category. Primary-only analyses are *strict*; adding Related classes gives the "
      "broader *Primary + Related* level, which is secondary and exploratory.")
h2("2.5 Unit of analysis and measures")
body0("The unit was a chemical–gene–relationship observation. The activity measure *A* was the family-balanced active proportion (the unweighted mean, over assay families, of the "
      "proportion of evaluable endpoints that were active). The outcome was 1 if a curated human CTD record of the same relationship type existed for the pair, else 0; a 0 means no "
      "compatible record was identified, not no effect. Records with the right chemical and gene but a different relationship type were counted as identifier-only and reported separately.")
h2("2.6 Inference safeguards")
body0("Inference rests on internal comparisons and resampling. The core set was specified before any activity–CTD comparison was run; later additions are labeled below.")
bullets([
    "• *Comparison and permutation null:* not-active observations form the comparison group. A restricted permutation null shuffled CTD labels across observations within each chemical (10,000 permutations; a companion test also stratified by relationship type), removing gene-level agreement while preserving chemical-level structure.",
    "• *Resampling:* a chemical-clustered bootstrap (2,000 resamples, fixed seed) gave the risk-difference and kappa intervals; the AUC intervals used 1,000 chemical-clustered resamples (Section 2.8). Grouped 10-fold cross-validation with folds assigned by chemical gave out-of-sample estimates for the predictive analyses.",
    "• *Sensitivity and family-level analyses:* pre-specified: three activity definitions; chemicals with any curated record (S1); identifier-confirmed links only (S2); ≥2 evaluable endpoints; exclusion of compound CTD interactions. Added post hoc: exclusion of FDA-regulatory-flagged chemicals and inclusion of Tier 2. Agreement was also compared within each assay family (Fisher exact tests with Benjamini–Hochberg adjustment).",
    "• *Validation:* 11 internal computational checks, plus a full rebuild of all endpoint states and observations from the raw files with zero mismatches (133,662 Tier 1 endpoint states; 12,151 observations), and a re-run of the mixed-model and cross-validation code by a graduate student in statistics outside the project, on a different R installation, which reproduced the reported estimates including both AUC gains.",
    "• *Blinding:* one reviewer’s assay-class labels were made blind to the other’s; endpoint reviews were independent; CTD data were not examined until endpoint classification and identity tiering were frozen.",
])
h2("2.7 Planned analysis")
body0("The plan and every later change were recorded with dates in a public decision log. The analysis hierarchy follows the dated amendments: (1) the strict-level descriptive comparison "
      "was primary; (2) the Primary + Related comparison was secondary; (3) mixed models were exploratory; (4) attention and use-class analyses were post hoc. A pre-specified, "
      "association-blind feasibility rule stated that if too little outcome variation existed for a model, the strict-level analysis would be descriptive. The rule triggered (6 "
      "CTD-positive observations; 3 chemicals with both outcomes at the strict level), so no strict-level mixed model was fitted.")
body("Descriptive analysis reported 2×2 tables of activity (A > 0) against curation, risk differences with chemical-clustered bootstrap 95% confidence intervals (CI), Cohen’s "
     "κ, and restricted permutation tests (Fisher exact tests were not used for the main comparison because observations within a chemical are not independent; they appear only in the family-level tests). At the Primary + Related level we fitted "
     "logistic models with chemical and gene random intercepts (lme4; Bates et al., 2015; R Core Team, 2024), each also as logistic regression with chemical-clustered standard errors. Activity was "
     "decomposed into a within-chemical component (observation *A* minus chemical mean *A*) and a between-chemical component (chemical mean *A*), with log endpoint count and relationship "
     "type; extended models added CTD-derived literature volume and curated-gene counts. Odds ratios (OR) are per 0.10 increase in *A*. Further exploratory analyses (29 tests in four analyses, none significant; a hurdle model of whether a chemical has any CTD record; a power simulation) are in the repository and are not reported here.")
h2("2.8 Independent attention and prediction (time-stamped post hoc analysis)")
body0("CTD-derived literature volume is partly circular (a chemical with no record scores zero), so a further analysis, time-stamped in the decision log before any counts were retrieved, "
      "measured attention independently of CTD from PubMed: chemical-name counts (title/abstract), gene-linked counts (NCBI gene2pubmed; Maglott et al., 2011) and pair-level "
      "co-mention counts, retrieved through NCBI E-utilities (National Center for Biotechnology Information, 2010) on 27 November 2026. Discrimination was compared by grouped 10-fold "
      "cross-validation with folds assigned by chemical (one fold assignment, fixed seed; generalization to new chemicals within the 183-gene panel, not to unseen genes). The key quantity "
      "was the AUC gain from adding activity to attention. *Main interval:* each AUC and the AUC gain carry a chemical-cluster bootstrap interval (1,000 resamples) of the pooled out-of-fold "
      "predictions. It captures which chemicals were sampled, but not variation from refitting the models or from the fold assignment. *Post hoc checks:* because of that omission, an "
      "Python re-implementation of the unadjusted comparison (written with the same AI assistant, so independent in code only) recomputed the gain over 100 random fold assignments and repeated the bootstrap with the model fitting and "
      "cross-validation redone inside each of 300 resamples (the *refitting-aware interval*). Neither check was repeated for the use-class-adjusted comparison. A further time-stamped post hoc analysis added a three-level use class from FDA technical-effect text, with a "
      "rule written in advance that robustness required the mixed-model between-chemical OR to exclude 1 and the AUC-gain interval to exclude 0. Finally, we searched PubMed titles "
      "and abstracts directly for each active-but-uncurated pair, to split the gap into “no identifiable co-mention” and “co-mentioned but not curated as this relationship.”")

# ----------------------------------------------------------------------------------------
# 3 Results
# ----------------------------------------------------------------------------------------
h1("3. Results")
body0("*Overview.* Three results organize this section. First, an evidence-coverage gap: most ToxCast-active observations have no compatible CTD record, and for most of those no PubMed "
      "co-mention could be identified (3.2). Second, agreement between activity and curation is weak, and what exists is chemical-level rather than gene-specific (3.3–3.4). Third, independent "
      "literature attention explains much of which pairs are curated but not all of the chemical-level association (3.5). Each analysis has the status set out in the dated amendments (Section 2.7): the "
      "strict-level comparison is the primary analysis, descriptive under the feasibility rule; the Primary + Related comparison is secondary; the models are exploratory; and the attention, "
      "use-class and co-mention analyses are time-stamped post hoc. We state this once here and flag only departures from it below.")
h2("3.1 Study population")
body0("Of 3,885 CAS-bearing records across the three FDA inventories (3,495 unique CAS numbers), 2,720 chemicals formed Tier 1; 786 had at least one eligible Category A ToxCast "
      "result and 705 an accepted CTD link. The analysis population was 523 chemicals (13.5% of CAS-bearing records, deliberately limited to chemicals present in both datasets), "
      "of which 250 (47.8%) had at least one curated human gene interaction in CTD (Table 1). These chemicals are better characterized than the inventory as a whole, and the "
      "findings should not be generalized to all FDA food-use chemicals.")
table("TABLE 1.", "Chemical identity and data-representation funnel from FDA source records to the analysis population.",
      ["Stage", "Retained", "Excluded"],
      [["FDA source records with a CAS number", "3,885", "0"],
       ["Collapse to unique CAS numbers", "3,495", "390"],
       ["Match to a single DSSTox record (exact CAS)", "3,441", "54"],
       ["Exclude unresolved / source-qualifier identities", "3,373", "68"],
       ["Exclude complex materials (UVCBs: oils, extracts, gums, polymers, proteins)", "2,941", "432"],
       ["Identity tiers: Tier 1 primary (Tier 2 kept for sensitivity analysis)", "2,720", "221 to Tier 2"],
       ["FDA regulatory-status flag (23 flagged chemicals kept)", "2,720", "0"],
       ["Tier 1 with ToxCast invitroDB v4.3 hit-call data (MC5–6)", "831", "1,889"],
       ["Tier 1 with ≥1 eligible gene-specific (Category A) endpoint", "786", "45"],
       ["**Analysis population:** eligible ToxCast result, accepted CTD link, no identity exclusion", "**523**", "263"]],
      [2.2, 0.5, 0.67], align=["l", "r", "r"])

h2("3.2 The evidence-coverage gap and curation candidates")
body0("The central descriptive finding concerns active observations with no compatible record. Of 222 ToxCast-active Primary + Related observations, 17 (7.7%) had a compatible CTD "
      "record, 14 (6.3%) a record of only another relationship type, and 191 (86.0%) no CTD record for the pair at all, so 205 (92.3%) lacked a compatible record (Fig. 2). At the strict "
      "level the corresponding counts were 6, 10 and 88 of 104 (84.6% with no record of any kind). These counts are descriptive. For 154 of the 205 (75%) a direct PubMed "
      "title-and-abstract search (time-stamped post hoc analysis, Section 2.8) found no chemical–gene co-mention; 33 (16%) had 1–4 co-mentioning papers and 18 (9%) had "
      "≥5. The 75% is best read as an upper bound on the share with truly no literature, since name-and-symbol searches miss synonyms, alternative gene names and other "
      "terminology. Conversely, about a quarter of uncurated active pairs were co-mentioned in the literature yet not curated as that relationship, which is directly actionable for "
      "curators. We provide a ranked candidate list of the 191 active observations with no CTD record of any kind (189 distinct chemical–gene pairs); the 88 at the strict level are a subset of the 191, not additional. The list is led by curcumin (64 active genes without a compatible CTD record), "
      "octyl gallate (18) and sodium lauryl sulfate (11) (Tables 2 and 3). This is a list of where evidence is thinnest, not a ranking of hazard.")
span(lambda: figure("Fig. 2.", "Evidence flow for the 222 ToxCast-active Primary + Related observations. Of 222, 17 had a compatible CTD record and 205 did not (14 of the 205 had a "
                    "record of only another relationship type; 191 had no CTD record for the pair). For 154 of the 205, a direct PubMed title-and-abstract search found no chemical–gene "
                    "co-mention (a literature gap); 33 and 18 had 1–4 and ≥5 co-mentioning papers (a curation gap).", "figure_evidence_flow.png", 6.3))
table("TABLE 2.", "Highest-ranked strict-level evidence-gap pairs: ToxCast-active observations with no CTD record of any kind, ranked by activity, endpoint count and (for ties) little "
      "CTD literature. All ten have A = 1.0. “PubMed” = papers whose title or abstract contains both the chemical name and the gene symbol (0 = none found).",
      ["#", "Chemical", "Gene", "Relationship", "PubMed"],
      [["1", "Curcumin", "CYP2C19", "activity", "8"],
       ["2", "D&C Orange No. 4", "TTR", "binding", "0"],
       ["3", "Nonanoyl 4-hydroxy-3-methoxybenzylamide", "CYP2C19", "activity", "0"],
       ["4", "Nonanoyl 4-hydroxy-3-methoxybenzylamide", "CYP2C9", "activity", "0"],
       ["5", "Nonanoyl 4-hydroxy-3-methoxybenzylamide", "CYP2D6", "activity", "0"],
       ["6", "Isopropenyl acetate", "MMP9", "activity", "0"],
       ["7", "3,7-Dimethyl-1-octanol", "MMP9", "activity", "0"],
       ["8", "Benzenethiol", "SERPINA7", "binding", "0"],
       ["9", "Furfural", "PTPN13", "activity", "0"],
       ["10", "Octyl gallate", "CYP1A2", "activity", "0"]],
      [0.2, 1.5, 0.58, 0.6, 0.47], break_before=True, align=["r", "l", "l", "l", "r"],
      note="The full ranked list (all 88 strict-level observations, which are included in the 191-observation broader list) is in the repository (release v1.0).")
table("TABLE 3.", "Chemicals with the most ToxCast-active genes that have no compatible CTD record (gene targets in the 183-gene Primary + Related panel). “No co-mention” uses the direct title-and-abstract search.",
      ["Chemical", "Active genes, no compatible record", "Of these, no co-mention", "FDA use class"],
      [["Curcumin", "64", "31", "unknown"],
       ["Octyl gallate", "18", "18", "other known use"],
       ["Sodium lauryl sulfate", "11", "11", "other known use"],
       ["Nordihydroguaiaretic acid†", "7", "5", "other known use"],
       ["Heptylparaben", "6", "6", "other known use"],
       ["Ethoxyquin", "6", "6", "other known use"],
       ["Farnesol", "6", "4", "flavoring"],
       ["Butyl p-hydroxybenzoate", "5", "5", "flavoring"],
       ["4-Methyl-7-diethylaminocoumarin", "5", "5", "unknown"],
       ["Ext. D&C Blue No. 1", "4", "4", "unknown"]],
      [1.3, 0.62, 0.62, 0.8], align=["l", "r", "r", "l"],
      note="†FDA status flag: prohibited with exceptions; the other chemicals carry no flag. This lists where evidence is thinnest, not hazard: broadly active chemicals such as "
           "curcumin may partly reflect assay interference, and activity is in vitro screening activity.")

h2("3.3 Agreement between screening activity and curated records")
body0("At the strict level only 3 chemicals and 3 genes showed both outcome values, so no model was estimated and the level is descriptive by design. A compatible CTD record existed "
      "for 6 of 104 active observations (5.8%; exact 95% CI 2.1–12.1%) and 0 of 350 not-active observations (exact 95% CI 0–1.0%); risk difference 0.058 (bootstrap 95% CI "
      "0.000–0.127); κ = 0.09 (Table 4, Fig. 3). The within-chemical permutation test could not distinguish this from chance (p = 0.26, 3 informative chemicals), a "
      "statement about sample size as much as biology. At the Primary + Related level (6,115 observations, 523 chemicals, 183 genes), a compatible record existed for 17 of 222 active "
      "observations (7.7%) versus 59 of 5,893 not-active (1.0%); risk difference 0.067 (0.033–0.115); κ = 0.10. The within-chemical permutation p was 0.14 (0.074 when also "
      "stratified by relationship type), indicating that much of the marginal difference reflects differences between chemicals rather than between genes within a chemical. The "
      "difference was present for activity-type relationships (0.085, 0.030–0.132) but absent for binding (−0.009, −0.057 to 0.084). It stayed positive in the other sensitivity analyses (Fig. 4), shrinking to 0.023–0.027 under the lenient and unfiltered "
      "definitions, and its interval included zero for observations with at least two evaluable endpoints (n = 545; 0.114, −0.015 to 0.282). Among assay families, only the Attagene inducible-reporter family remained significant after Benjamini–Hochberg adjustment (17.4% vs 1.0%; adjusted "
      "p = 0.0016), resting on small counts within one family.")
table("TABLE 4.", "Agreement between ToxCast activity and a compatible CTD record. Cells are observations with a compatible record over all observations in the group. RD = risk "
      "difference (active minus not active) with chemical-clustered bootstrap 95% CI; κ = Cohen’s kappa.",
      ["Level", "Activity def.", "Active", "Not active", "RD (95% CI)", "κ"],
      [["Strict", "strict", "6 / 104", "0 / 350", "0.058 (0.000–0.127)", "0.09"],
       ["Strict", "lenient", "7 / 183", "0 / 350", "0.038 (0.007–0.068)", "0.05"],
       ["Strict", "unfiltered", "9 / 255", "0 / 350", "0.035 (0.004–0.071)", "0.04"],
       ["Prim.+Rel.", "strict", "17 / 222", "59 / 5,893", "0.067 (0.033–0.115)", "0.10"],
       ["Prim.+Rel.", "lenient", "33 / 1,001", "59 / 5,866", "0.023 (0.010–0.036)", "0.04"],
       ["Prim.+Rel.", "unfiltered", "50 / 1,360", "58 / 5,853", "0.027 (0.013–0.042)", "0.04"]],
      [0.5, 0.52, 0.52, 0.58, 0.93, 0.3], align=["l", "l", "r", "r", "l", "r"],
      note="The first row is the primary pre-specified analysis (descriptive under the feasibility rule).")

span(lambda: figure("Fig. 3.", "Most ToxCast-active chemical–gene observations have no compatible CTD record. Share of observations with a CTD record of the same relationship "
                    "(blue), a record for the pair but a different relationship only (orange), or no record for the pair (grey), for active and not-active observations at the strict "
                    "level (n = 104 and 350) and the Primary + Related level (n = 222 and 5,893).", "fig1_coverage.png", 3.8))
span(lambda: figure("Fig. 4.", "Risk difference (active minus not active) in having a compatible CTD record, with sensitivity analyses. Points are risk differences with 95% "
                    "chemical-clustered bootstrap CIs at the strict level (top, descriptive) and Primary + Related level (bottom, exploratory), under variations in relationship type, "
                    "chemical subset, identity confirmation and cytotoxicity filtering.", "fig2_risk_difference.png", 3.6))

h2("3.4 Where the association lives: chemical-level, not gene-specific")
body0("Decomposition showed that the broader-level association is carried by between-chemical variation (Table 5, Fig. 5). Within a chemical, a gene with higher relative activity "
      "was not more likely to have a CTD record (OR 1.10 per 0.10 increase in *A*, 95% CI 0.97–1.23, mixed model; 1.04, 0.91–1.18, clustered logistic). Between chemicals, mean "
      "activity was positively associated (OR 1.87, 1.48–2.37 mixed; 1.32, 1.20–1.45 clustered). CTD-derived literature volume was strongly associated with curation (OR 3.52 per SD "
      "in the binary-active model) and partly absorbed the between-chemical activity association (OR 1.39 with volume vs 1.87 without), but that measure is circular by construction. "
      "Estimates showed separation-like instability (very large gene random-effect variance; binary-active Model D: OR 3.64 mixed vs 1.08 clustered), so directions are more "
      "trustworthy than magnitudes.")

MODEL_ROWS = [
    ["**Panel 1: CTD-derived literature volume**", "", "", ""],
    ["A: activity only", "Within-chemical activity (per 0.10)", "1.10 (0.97–1.23)", "1.04 (0.91–1.18)"],
    ["", "Between-chemical activity (per 0.10)", "1.87 (1.48–2.37)", "1.32 (1.20–1.45)"],
    ["B: + literature volume", "Within-chemical activity", "1.10 (0.98–1.24)", "1.05 (0.91–1.22)"],
    ["", "Between-chemical activity", "1.39 (1.12–1.74)", "0.96 (0.82–1.11)"],
    ["", "Literature volume (per SD)", "3.19 (2.21–4.60)", "2.15 (1.75–2.64)"],
    ["C: + volume, gene count", "Within-chemical activity", "1.10 (0.98–1.24)", "1.06 (0.91–1.22)"],
    ["", "Between-chemical activity", "1.39 (1.11–1.73)", "0.95 (0.79–1.14)"],
    ["D: binary activity + volume", "ToxCast-active (binary)", "3.64 (1.28–10.36)", "1.08 (0.30–3.85)"],
    ["", "Literature volume (per SD)", "3.52 (2.44–5.08)", "2.02 (1.73–2.36)"],
    ["**Panel 2: attention measured independently of CTD (PubMed)**", "", "", ""],
    ["M1: + chemical attention", "Between-chemical activity (per 0.10)", "1.90 (1.48–2.45)", "1.30 (1.15–1.46)"],
    ["", "Chemical attention (per SD)", "1.62 (1.09–2.40)", "1.08 (0.74–1.57)"],
    ["M3: + gene and pair attention", "Within-chemical activity (per 0.10)", "1.08 (0.96–1.21)", "1.03 (0.91–1.17)"],
    ["", "Between-chemical activity (per 0.10)", "1.84 (1.42–2.38)", "1.32 (1.17–1.48)"],
    ["", "Gene attention (per SD)", "1.19 (0.35–4.03)", "1.87 (1.33–2.65)"],
    ["", "Pair attention (per SD)", "1.34 (1.11–1.61)", "1.25 (1.13–1.37)"],
]

h2("3.5 Independent attention and predictive contribution")
body0("Replacing the circular CTD-derived measure with independent PubMed attention (6,115 observations, 6,069 distinct pairs, with complete data) gave three results. First, attention predicted curation sharply: "
      "record rates rose from 1.0% (no gene-linked paper mentioning the chemical) to 7.2% (1–4 papers) to 14.3% (≥5 papers) (Fig. 6A). Second, the between-chemical activity association persisted "
      "essentially unchanged with attention in the model (OR 1.84–1.90 vs 1.87 without), unlike with the circular measure, and the within-chemical OR stayed near 1 (1.08, "
      "0.96–1.21; Table 5, Panel 2). Third, in chemical-held-out cross-validation, activity plus attention reached an area under the ROC curve (AUC) of 0.730 versus 0.687 for "
      "attention alone (gain 0.043, 0.009–0.077; activity alone 0.710; Fig. 6B). After adjustment for use class the gain was similar (0.037) but its interval included zero "
      "(−0.003 to 0.078), so by the pre-stated robustness rule this chemical-level predictive contribution is suggestive and exploratory, not firm. Two post hoc checks of the unadjusted gain (Section 2.8) show how much weight its interval deserves. Across 100 random fold assignments "
      "the gain averaged 0.041 (range 0.024–0.061) and was always positive. A refitting-aware bootstrap, with cross-validation repeated inside each of 300 resamples, gave a wider interval "
      "(0.007–0.135) that still excluded zero. With a different single fold assignment and no refitting, however, the lower end of the ordinary interval was about 0.000, so whether it excludes "
      "zero depends on the split. The ordinary interval (0.009–0.077) is the main reported result; the refitting-aware interval is a post hoc check that better reflects uncertainty about the "
      "whole procedure, and neither replaces the other.")

span(lambda: table("TABLE 5.", "Models of a compatible CTD record at the Primary + Related level (odds ratios, 95% CI). Models A–D use CTD-derived literature volume "
                   "(circular by construction); M1 and M3 use independent PubMed attention (log(1 + count), standardized: chemical = papers naming the chemical; gene = papers linked "
                   "to the gene; pair = papers with both). M0 is identical to Model A. Mixed = chemical and gene random intercepts; clustered = logistic with chemical-clustered "
                   "standard errors. Estimates are unstable; see Section 4.5.",
                   ["Model", "Term", "Mixed model OR (95% CI)", "Clustered logistic OR (95% CI)"],
                   MODEL_ROWS, [1.55, 2.3, 1.55, 1.6], align=["l", "l", "l", "l"], size=7.4))
span(lambda: figure("Fig. 5.", "Exploratory models of CTD representation. Odds ratios (95% CI, log scale) from mixed models (blue) and logistic models with chemical-clustered standard "
                    "errors (orange). Within-chemical activity shows no clear association; the between-chemical association weakens once circular literature volume is included; "
                    "literature volume has the strongest association. Model D uses binary activity and is unstable.", "fig3_models.png", 4.4))
span(lambda: figure("Fig. 6.", "Independent literature attention and CTD records. (A) Share of Primary + Related observations with a compatible CTD record by number of PubMed papers about "
                    "the gene that mention the chemical (none, 1–4, ≥5). (B) Cross-validated AUC (folds assigned by chemical; 95% chemical-cluster bootstrap intervals) for "
                    "predicting a CTD record from activity alone, independent attention alone, and both; adding activity to attention raised AUC by 0.043 (0.009–0.077).",
                    "fig4_attention.png", 5.2))

# ----------------------------------------------------------------------------------------
# 4 Discussion
# ----------------------------------------------------------------------------------------
h1("4. Discussion")
h2("4.1 The coverage gap")
body0("For FDA-listed food chemicals represented in both datasets, 205 of 222 screening-active observations (92%) have no compatible curated record, and 191 (86%) have no CTD record of any kind for the pair. For three-quarters of the 205, no "
      "co-mention could be identified in PubMed titles and abstracts (an upper bound, given search limits), so most database silence tracks missing literature rather than demonstrated "
      "absence of effect. The remaining quarter were co-mentioned but not curated as that relationship, a curation gap rather than a literature gap. This is an observational statement "
      "about evidence, not biology, but it bears directly on how curated databases are used in prioritization and risk communication.")
h2("4.2 Chemical-level, not gene-level, agreement")
body0("Chemicals with more overall ToxCast activity tend to have more curated evidence, and the association survived adjustment for independent literature attention "
      "(OR 1.84–1.90). Within a chemical, the genes showing activity were no more likely to be curated (OR 1.10, 0.97–1.23), and the pre-specified strict-level comparison had only three "
      "informative chemicals. The hypothesis is therefore not confirmed at the gene level and is supported only modestly at the chemical level. The within-chemical null is the least "
      "certain estimate here, because 58% of genes are measured by a single endpoint; it should not be read as proof of no gene-level relationship.")
h2("4.3 Attention explains curation, but not all of the association")
body0("Pair-level attention raised the record rate about 15-fold (1.0% to 14.3%), so attention is the dominant driver of which pairs are curated. Yet the between-chemical activity "
      "association persisted with independent attention measures, and activity added a small cross-validated contribution beyond attention (AUC gain 0.043; Section 3.5 gives its "
      "status). Screening activity may therefore flag chemicals worth a closer look, but it does not say which target to study.")
h2("4.4 Implications and candidate list")
body0("The absence of a curated record should not be read as evidence of no effect or of safety. Curators could treat “no identifiable co-mention” and "
      "“co-mention without a matching curated record” as separate triage categories: the first calls for primary research, the second for curation. The ranked list of 191 "
      "observations (88 at the strict level) is a concrete work queue, and the pipeline allows the comparison to be repeated as ToxCast and CTD evolve.")
h2("4.5 Limitations")
bullets([
    "• *Assay coverage and classification:* reviewer agreement on endpoint classification was moderate (multi-category κ = 0.49), and 115 of 198 genes are measured by a single endpoint, so gene-level activity cannot be separated from assay-specific artifact for most genes.",
    "• *Model stability:* the mixed models showed separation-like behavior (very large gene random-effect variance), and some estimates diverged between model classes.",
    "• *Attention measurement:* PubMed name queries miss synonyms and match generic terms, so attention is measured with error, and residual confounding could make activity look more informative than it is. CTD curates from the same literature, so only the activity increment is informative.",
    "• *AUC uncertainty:* the main intervals (1,000 chemical-cluster bootstrap resamples of pooled out-of-fold predictions from one fold assignment) omit refitting and fold-assignment variation and may be too narrow; an outside statistical reading judged them somewhat too narrow and noted that whether the gain excludes zero depends on the split. Post hoc checks (Section 3.5) gave a wider refitting-aware interval (0.007–0.135) and gains of 0.024–0.061 across fold assignments, but were not repeated for the use-class-adjusted comparison.",
    "• *Population selection:* the 523 chemicals (13.5% of CAS-bearing FDA records) are the better-characterized subset present in both datasets.",
    "• *Confounding:* the chemical-level association may reflect unmeasured properties (promiscuity, chemical class, exposure, toxicity that attracts both screening and research); a crude use-class adjustment left the between-chemical odds ratio essentially unchanged (1.87 to 1.82) but reduced the AUC gain to 0.037, with an interval that includes zero, so it did not meet our robustness criterion.",
    "• *Scope:* ToxCast measures in vitro bioactivity, not human toxicity or exposure, and the co-mention search covers titles, abstracts, chemical names and gene symbols only.",
    "• *Multiplicity and incomplete checks:* many analyses were run and no correction for multiple testing was applied. A restricted-assay-universe sensitivity analysis was not performed, the 50-chemical Dashboard review had a single reviewer, and the 30-chemical Dashboard spot check was a scripted CAS comparison with no human reviewer.",
])
h2("4.6 Future directions")
body0("The comparison can be rerun as new ToxCast and CTD releases appear; more assays per gene would strengthen the gene-level test; and the co-mentioned-but-uncurated quarter of "
      "the gap list is a near-term target for curators. The attention-adjusted concordance framework could also be applied to other curated resources, such as drug-target databases, "
      "and to disease annotations.")

h1("5. Conclusion")
body0("For FDA-listed food-use chemicals, most screening-active chemical–gene observations (205 of 222, 92%) have no compatible curated record, and for three-quarters of those no identifiable "
      "chemical–gene co-mention exists in PubMed titles and abstracts. A missing curated record is therefore best understood as missing evidence, not evidence of absence. The "
      "limited agreement that does exist tracks chemical-level screening activity together with literature availability, not gene-specific agreement. The study provides a reproducible "
      "benchmark, an attention-adjusted analysis, and a ranked list of screening-active pairs for curation and follow-up. These are suggestions for where to look next, not evidence of harm.")

h1("6. Data and code availability")
body0("Raw data are public (U.S. FDA; U.S. EPA ToxCast and DSSTox; CTD) and are not redistributed; the name, date and SHA-256 checksum of each file are recorded "
      "(docs/data_versions.csv for the ToxCast, CTD and PubMed files; docs/data_log_raw.txt for the FDA and DSSTox files). Analysis code (Python and R), derived tables and the dated decision log are public at "
      "https://github.com/chloeli8350/signal-vs-record; results correspond to release v1.0 (Zenodo DOI 10.5281/zenodo.24667058). Python dependencies are listed in requirements.txt; R package versions "
      "are recorded in the decision log (renv.lock does not pin them). Every estimate traces to saved results in the repository, except the fold-assignment and refit-bootstrap AUC checks, which scripts/35_auc_replication_check.py prints and the decision log records.")
h1("7. Use of AI assistance and human verification")
body0("The research question, hypothesis and study design, the decisions about which analyses to run and keep, the expert reviews and adjudications, and all final decisions about "
      "content and claims were made by the authors. Two reviewers labeled the 65 sampled endpoints and the 19 assay-class labels, with adjudication; the authors state that the reviewers were the two authors, that one class-label set was made blind, and that no AI model acted as a reviewer. The repository's early review files, however, named an AI model as one endpoint reviewer, and the decision log records the reviewer order as unreconciled (docs/decision_log.md; docs/AI_USAGE.md). The authors "
      "audited 60 linked chemicals for identity; one author reviewed the 50-chemical Dashboard sample, and the authors state they verified every AI-flagged identity row (109 of 128 CAS-differing rows were screened only by the AI beforehand). A graduate student in statistics outside the project re-ran the "
      "model and cross-validation code. An AI assistant served as a supporting tool: it drafted and ran the analysis scripts, built figures and tables, ran an initial screen on candidate "
      "identity links, ran the PubChem and Dashboard lookups, searched the web for references, drafted initial text and figure captions, and helped condense and reformat the text for conference layout without altering any analytical value. Each AI-assisted "
      "step is logged with dates in the repository decision log, and docs/AI_USAGE.md gives the full account, including the tool. The authors reviewed the manuscript and state that they rewrote the Discussion in their own words and verified the references from PubMed; the AI drafted the first versions of the abstract and Discussion and checked references by web search. The authors take full responsibility for the content.")
h1("8. Acknowledgments")
body0("We thank a graduate student in statistics at the University of North Carolina at Chapel Hill for independently re-running the model and "
      "cross-validation code. The study used only publicly available data from the U.S. FDA, U.S. EPA (ToxCast and DSSTox), "
      "NCBI and the Comparative Toxicogenomics Database.")
h1("9. Research interpretation statement")
body0("This study evaluates agreement between experimental screening evidence and curated literature evidence. Neither a ToxCast hit nor the absence of a CTD interaction record "
      "independently establishes human toxicity or safety.")

# ----------------------------------------------------------------------------------------
# References
# ----------------------------------------------------------------------------------------
h1("References")
REFS = [
    "Arowolo, O., and A. Suvorov. 2024. Underexplored molecular mechanisms of toxicity. *J. Xenobiotics* 14(3): 939–949. doi:10.3390/jox14030052",
    "Bates, D., M. Mächler, B. Bolker, and S. Walker. 2015. Fitting linear mixed-effects models using lme4. *J. Stat. Softw.* 67(1): 1–48. doi:10.18637/jss.v067.i01",
    "Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, M. Strong, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. Mattingly. 2025. Comparative Toxicogenomics Database’s 20th anniversary: update 2025. *Nucleic Acids Res.* 53(D1): D1328–D1334. doi:10.1093/nar/gkae883",
    "Davis, A. P., T. C. Wiegers, D. Sciaky, F. Barkalow, B. Wyatt, J. Wiegers, R. McMorran, S. Abrar, and C. Mattingly. 2026. Comparative Toxicogenomics Database: update 2027. *Nucleic Acids Res.* (advance article). doi:10.1093/nar/gkag1041",
    "Doktorova, T. Y., N. O. Oki, T. Mohorič, T. E. Exner, and B. Hardy. 2020. A semi-automated workflow for adverse outcome pathway hypothesis generation. *Regul. Toxicol. Pharmacol.* 114: 104652. doi:10.1016/j.yrtph.2020.104652",
    "Filer, D. L., P. Kothiya, R. W. Setzer, R. S. Judson, and M. T. Martin. 2017. tcpl: the ToxCast pipeline for high-throughput screening data. *Bioinformatics* 33(4): 618–620. doi:10.1093/bioinformatics/btw680",
    "Grulke, C. M., A. J. Williams, I. Thillanadarajah, and A. M. Richard. 2019. EPA’s DSSTox database: history of development of a curated chemistry resource supporting computational toxicology research. *Comput. Toxicol.* 12: 100096. doi:10.1016/j.comtox.2019.100096",
    "Hu, B., E. Gifford, H. Wang, W. Bailey, and T. Johnson. 2015. Analysis of the ToxCast chemical-assay space using the Comparative Toxicogenomics Database. *Chem. Res. Toxicol.* 28(11): 2210–2223. doi:10.1021/acs.chemrestox.5b00369",
    "Karmaus, A. L., D. L. Filer, M. T. Martin, and K. A. Houck. 2016. Evaluation of food-relevant chemicals in the ToxCast high-throughput screening program. *Food Chem. Toxicol.* 92: 188–196. doi:10.1016/j.fct.2016.04.012",
    "Karmaus, A. L., T. D. Trautman, M. Krishan, D. L. Filer, and L. A. Fix. 2017. Curation of food-relevant chemicals in ToxCast. *Food Chem. Toxicol.* 103: 174–182. doi:10.1016/j.fct.2017.03.006",
    "Kosnik, M. B., A. Planchart, S. W. Marvel, D. M. Reif, and C. J. Mattingly. 2019. Integration of curated and high-throughput screening data to elucidate environmental influences on disease pathways. *Comput. Toxicol.* 12: 100094. doi:10.1016/j.comtox.2019.100094",
    "Kosnik, M. B., and D. M. Reif. 2019. Determination of chemical-disease risk values to prioritize connections between environmental factors, genetic variants, and human diseases. *Toxicol. Appl. Pharmacol.* 379: 114674. doi:10.1016/j.taap.2019.114674",
    "Maglott, D., J. Ostell, K. D. Pruitt, and T. Tatusova. 2011. Entrez Gene: gene-centered information at NCBI. *Nucleic Acids Res.* 39(suppl_1): D52–D57. doi:10.1093/nar/gkq1237",
    "National Center for Biotechnology Information. 2010. *Entrez Programming Utilities Help.* https://www.ncbi.nlm.nih.gov/books/NBK25501/",
    "Oki, N. O., and S. W. Edwards. 2016. An integrative data mining approach to identifying adverse outcome pathway signatures. *Toxicology* 350–352: 49–61. doi:10.1016/j.tox.2016.04.004",
    "R Core Team. 2024. *R: A Language and Environment for Statistical Computing.* R Foundation for Statistical Computing, Vienna. https://www.R-project.org/",
    "Richard, A. M., R. S. Judson, K. A. Houck, et al. 2016. ToxCast chemical landscape: paving the road to 21st century toxicology. *Chem. Res. Toxicol.* 29(8): 1225–1251. doi:10.1021/acs.chemrestox.6b00135",
    "U.S. Environmental Protection Agency. 2025. ToxCast invitrodb version 4.3. doi:10.23645/epacomptox.6062623.v14",
    "U.S. Food and Drug Administration. 2026. Substances Added to Food (formerly EAFUS). https://www.hfpappexternal.fda.gov/scripts/fdcc/index.cfm?set=FoodSubstances",
]
for r in REFS:
    para(r, size=7.8, indent=0.18, first=-0.18, after=1.5, align="l")

# footer with page number
footer = doc.sections[0].footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag:
        fc = OxmlElement("w:fldChar")
        fc.set(qn("w:fldCharType"), tag)
        r._r.append(fc)
    else:
        it = OxmlElement("w:instrText")
        it.set(qn("xml:space"), "preserve")
        it.text = txt
        r._r.append(it)
r.font.size = Pt(8)
r.font.name = FONT

core = doc.core_properties
core.title = "A Missing Record Is Not Evidence of Absence"
core.author = "Chloe Li; Vivek Mav"
core.subject = "ToxCast vs CTD evidence coverage for FDA food-use chemicals"

out = HERE / "signal_vs_record_conference.docx"
doc.save(out)
subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", str(HERE), str(out)], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print("wrote", out, "and PDF")
