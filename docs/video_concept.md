# NCISC video concept: "Signal vs. Record"

DRAFT for Chloe and Vivek to edit. Length: about 2:30 to 3:00. Every number below comes from `README.md` and `results/`, so check against the final paper before recording.

## One-line pitch
We lined up what a lab robot *measured* (EPA ToxCast) against what scientists have *written down* (CTD) for chemicals in our food, and found that most of the measured signal has no matching record.

## Visual language
- Dark background. Two colours only: **cyan = signal** (ToxCast), **amber = record** (CTD). Grey = "no record".
- These match the paper figures (blue, orange, grey), so the figures drop in without clashing.
- Clean and scientific; the animation does the work.

## Storyboard

| # | Time | On screen | Transition | Voiceover (draft) |
|---|---|---|---|---|
| 1 | 0:00-0:12 | Close on a pantry shelf. Ingredient labels blur into a cloud of chemical names. | Labels dissolve into dots | "Thousands of chemicals are allowed in our food. What do we actually know about them?" |
| 2 | 0:12-0:35 | **The funnel.** 3,970 FDA records fall through filters: 2,720 confidently identified, 831 with ToxCast data, 523 in the final comparison. Dots drop out at each gate. | Funnel narrows into a single glowing dot | "We matched FDA food chemicals across databases, and kept a count of everything lost along the way." |
| 3 | 0:35-0:55 | **Two worlds.** Left: a plate of lab wells lighting up (signal). Right: a stack of papers and a library (record). A thread connects a chemical to a gene across both. | Split screen, wells and pages merge into one network | "ToxCast tests chemicals against human genes in robot-run assays. CTD collects what published studies report. Same chemical, same gene: do they agree?" |
| 4 | 0:55-1:15 | **Rules before results.** A timeline of git tags lighting up in order (`tier1_v1` to `step14_results_v1`), each locking with a padlock click. | Padlock chain scrolls into the next scene | "We wrote and froze every rule before looking at the results, so we couldn't tune the study toward an answer." |
| 5 | 1:15-1:55 | **The reveal.** Animate Fig 1: bars grow left to right. Grey dominates (85% of ToxCast-active pairs have no CTD record). A small blue sliver (6%) pulses. | Zoom into the grey, which turns into fog | "Where ToxCast saw activity, 85% of pairs had no matching record. Where it saw none, almost no record either." |
| 6 | 1:55-2:20 | **The twist.** Fog clears into three stacks by amount of published research (low, mid, high). Only the high stack has matches. Low and mid are dark. | Stacks morph into a bar chart | "The agreement isn't evenly spread. It only shows up for heavily studied chemicals. The record follows attention, not just biology." |
| 7 | 2:20-2:40 | **Evidence-gap map.** Our priority list as glowing points: strong signal, almost no literature. | Points become a ranked list | "A gap in the record isn't a safe result. It's a question. Our list shows where to look first." |
| 8 | 2:40-3:00 | Title card, repo link, one-line AI-use disclosure, team names. | Fade to black | "No safety claim about any single chemical. Just a clearer picture of what we know, and what we don't." |

## Essentials the video must include
1. The question and the two data sources (EPA ToxCast and CTD).
2. The funnel counts, which show the work is careful.
3. Pre-registration (frozen rules and tags). This is the project's strongest credibility point.
4. The headline result and the literature-volume twist.
5. An honest caveat: strict-level result is small (6 matched observations; CI touches zero), and disagreement is not proof of harm or safety.
6. AI disclosure, in your own words. NCISC has no published AI policy (`docs/competition_rules.md`), so stating it plainly protects you.

## How to make it
- **Fast route:** Canva or CapCut, with the two paper figures and simple shapes. Doable in a day.
- **Polished route:** build the funnel and bar animations in code (Python or a web page, screen-recorded), then edit in DaVinci Resolve (free). I can generate these animation clips from the real result files.
- Music: a calm, minimal track at low volume. Record voiceover last.

## Things to confirm before filming
- Final numbers (the README notes the 44 vs 45 endpoint mismatch and Amendment L is not yet run on real data, so scene 7 should wait on it).
- Whether NCISC sets a video length or format. I couldn't find any rules, so check the submission page.
- That scene 6 matches the paper's wording on literature volume.
