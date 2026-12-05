# UI spec: NPW with fitted nuisance estimates

Written before any page code, 2026-12-02. The site is a static Vite build with no framework.

## Audience and job

Readers who know clinical prediction models and want to see, in a few minutes, what the paper set out to measure, whether our reimplementation matched it, and what changed when the nuisance estimates were fitted instead of simulated. The page has one job: let a reader open any of the 150 sealed repetitions, read its figures, set it against another and keep a checked record of the comparison.

## Direction

- Product: an independent check of one estimator for scoring a risk model on randomized trial data, with a bench for the 150 sealed repetitions.
- Character: exact, clerical, a little warm.
- World: the paperwork of a randomized trial. Case report forms with comb fields, boxes printed in a drop-out colour so a scanner ignores them, entries in blue-black ballpoint ink, an allocation count for each arm.
- Moments: the evidence sheet of the bench, where a repetition's figures are entered into comb boxes, and the one chart, where all 150 paired differences sit on a common scale with the selected repetition marked.
- Signature: comb fields. Figures entered one digit per box in drop-out pink, the values in ink. Used for the key figures of the saved repetition and the bench, nowhere else.

## Type pairing

System stacks, no downloaded fonts. Athelas for headings (fallback Georgia, serif), Verdana for text, labels and controls (fallback Tahoma, sans-serif), Menlo for figures, repetition ids and comb fields (fallback monospace). Verdana is the face of many clinical record screens and stays legible at small sizes. Two weights, 400 and 600 for rare emphasis. Sizes from one 1.25 scale on a 16px base: 13, 14, 16, 20, 25, 32. Headings use size and colour for hierarchy, never 700 to 900. Figures use tabular numerals.

## Palette with contrast

Measured with `python3 -m prt contrast website/palette.json` (every pair is listed there; text pairs need 4.5 to 1, lines and controls 3 to 1).

| Role | Light | Dark |
|---|---|---|
| Page (form paper) | #fbfaf8 | #15171d |
| Raised surface | #ffffff | #1d2029 |
| Ink, primary text | #1d2333 | #eceaf0 |
| Secondary text | #434a5c | #c5c8d3 |
| Muted text | #5c6273 | #a3a7b5 |
| Control border and chart dots | #6b7183 | #8d92a3 |
| Accent, drop-out pink | #f0b3c4 | #f0b3c4 |

The accent never carries meaning alone: the selected repetition also gets an ink ring in the chart and the word "selected" in the sheet. Ink on pink is 8.9 to 1. The primary button is ink with paper text, so the pink stays for the form boxes and the selection.

## Spacing

4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Cards pad 24, page edges 24 on phones and 32 above 48rem. Space inside a group is smaller than space between groups: 8 inside a field, 16 between fields, 48 between sections.

## Layout archetype

Case report form split. First screen: question, the paper's released result, our finding with its denominator and the control result on the left; one saved repetition's form on the right with one action, "Open it in the bench". Below: the paper half beside our half, each claim under a heading that names its setting. Then the repetition bench (picker, previous and next, compare picker, step-through, export) with the comb-field evidence sheet and the one chart. Then closed disclosures for the application, extension, reproduction, methods and limits, evidence, sources and licences. Stacks into one column under 60rem. The base layer's `.stack-grid` and `.pair-list` keep 200% and 250% text readable.

## Signature visualisation from the research object

The study's unit is the repetition: 200 sampled rows, 60 models scored by each arm, and one paired difference D, the fitted arm's mean absolute AUROC error minus the matched arm's. The chart is a strip of all 150 D values on one horizontal scale with the zero line, the protocol's 0.002 margin, the cohort mean and its 95% interval. The selected repetition is a pink dot with an ink ring, the compared one an ink ring with no fill. It is the only chart on the page. The comb fields carry the repetition's D, calibration slope and treated count.

## Control states

Buttons and selects are at least 44px tall with a 3px ink focus ring offset 2px. Hover is a surface step inside `@media (hover: hover)`. Pressed buttons use `aria-pressed`. Disabled Previous and Next at the ends of the cohort. The step-through button reads Play, Pause or Replay and a live status line says "playing", "paused" or "done". Loading shows `aria-busy` on the status line; a failed load shows an explained error with Retry.

## Motion

One user-started step-through over the 150 repetitions in order of calibration slope, 80 ms a step, finite, pausable, paused when the tab is hidden. Under reduced motion the Play button is hidden and the picker and Previous and Next do the same job. Transitions are colour and background only, 120 ms ease-out. No entrance animation.

## Copy tone

Plain sentences with denominators. The headline stays "inconclusive". Claims are the 13 sentences in claims.json, rendered from data.json with their evidence labels. Headings name the setting they cover. No exclamation marks, no trailing periods on labels and buttons, sentence case, no hype.

## References used and the decision each informed

1. unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: the five-line direction, one accent used rarely, quiet chrome with the richness in one moment, the checklist used for the screenshot review in UNSLOP_REVIEW.md.
2. The /ui skill's design method and type scale: the token plan written before code, the 1.25 type scale, the rule that a project's own guidelines win over the skill's toolbar and editor, which this static study site does not carry.
3. The package standard's website section: the first-screen contents, the disclosure list, the footer lines and the provenance export with a bundled checker.
4. The paper's synthetic Figure 2 as replayed from the authors' released outputs: the chart shows our paired difference per repetition instead of redrawing the paper's bars, since the released values are already stated as a claim.
5. Trial paperwork conventions (comb fields and drop-out colour boxes on scanned forms): the signature and the accent.
