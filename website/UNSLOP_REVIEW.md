# Unslop review

Method: unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md. Reviewed 2026-12-02 on the QA screenshots of the build that passed QA run 2 (42 of 42 checks). Three screenshots opened: qa/screenshots/desktop-home.png, and contact sheets of qa/screenshots/tablet-text-200.png and qa/screenshots/phone-text-250.png tiled into strips (qa/review/), because the enlarged-text captures are 15,045 and 32,101 px tall.

## Direction

- Product: an independent check of one estimator for scoring a risk model on randomized trial data, with a bench for the 150 sealed repetitions.
- Character: exact, clerical, a little warm.
- World: randomized trial paperwork, comb fields printed in a drop-out colour, entries in blue-black ink.
- Moments: the comb-field evidence sheets and the one paired-difference strip.
- Signature: comb fields, used only for the saved repetition and the two bench sheets.

## Signs found and fixed

1. Comb fields broke across lines in the middle of a figure: the saved repetition card at desktop width, and every bench sheet at 200% text, where the label column left the boxes one digit wide so each figure ran down the page one digit per line. Fix: labels sit above values, and the boxes no longer wrap; they shrink to fit the row. A probe after the fix found each of the 9 comb rows on one line at desktop, at 200% text on the tablet and at 250% text on the phone.
2. A pink side stripe marked the selected sheet. Side stripes are decoration. Fix: removed; each sheet heading now carries the same mark the chart uses (pink dot with an ink ring for the selected repetition, open ink ring for the compared one), so the mark doubles as the chart legend.
3. Automatic hyphenation split words across lines in body copy and in the mono claim tags at desktop and tablet widths. Fix: hyphenation is manual above phone width and stays automatic only on phones, where long words at 250% text need it.
4. The first screen at 1440 by 900 cut off the control result. Fix: the control result moved under the saved repetition in the right column, the headline got a wider measure (two lines instead of three) and the masthead padding dropped from 48 to 32 px. The control claim now ends at 853 px.
5. Chart labels were oversized at desktop because the SVG stretched to the full card width, and the chart was cut off at 200% text. Fix: the strip is capped at 832 px and has a 600 px minimum width inside its scroll region; tick labels are 12 px mono in the muted text colour.
6. The arm table had its figures far from their labels on desktop and was forced wider than its card at 200% text. Fix: the table is capped at 44rem and has no minimum width.

## Checked and left as is

- Surfaces and colour: one tinted neutral ramp, three text roles, one accent (drop-out pink) used for comb boxes and the selected repetition only. No gradients, glows, blobs or coloured shadows.
- Type: Athelas headings at weight 400, Verdana text, Menlo figures with tabular numerals, sentence case, no uppercase tracked labels, no italic emphasis.
- Icons: none; no emoji anywhere.
- Copy: no exclamation marks, no greeting, no hype words, no trailing periods on labels and buttons. The headline names the question and the verdict stays "inconclusive".
- Components: one primary action on the first screen ("Open it in the bench") and one in the bench ("Download this comparison"); the rest are plain controls. One chart.
- Motion: one user-started, finite step-through; colour and background transitions at 120 ms; no entrance animation; Play is hidden under reduced motion.
- Template check: swapping in another study's name would leave comb fields of AUROC error differences and a strip of 150 paired differences, which only fit this study.

## Not checked

- The builds after these fixes were checked by QA runs 3 and 4 (42 of 42 each) and by a layout probe, not by a fourth screenshot, because the stage allows three screenshots.
- No screen reader session and no test with readers.
