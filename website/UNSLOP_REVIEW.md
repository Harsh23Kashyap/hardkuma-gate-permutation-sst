# Unslop review

Signs list: unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screens reviewed as images: qa/screenshots/desktop-home.png (first QA pass), phone-text-250.png (first pass) and tablet-text-200.png (after fixes). Three screenshots in total.

## Audit by group

- Surfaces and color: one paper surface, one wine accent used on the key figures, the own-gates bar, the word ticks and the export button. No gradients, glows or washes. Hairlines at #d9d1ca. No sign found.
- Type: headings at weight 500, sentence case labels, no tracked uppercase, numbers in one format with tabular figures. Found: the fact rows in the case bench were set in Menlo, so prose read as code. Fixed: Menlo now only on figures, tokens and table cells.
- Icons: none used. No sign found.
- Spacing: 8, 16, 24, 32, 48 steps only. No sign found.
- Copy: no exclamation marks, no hype words, labels without trailing periods. Found: "The paper shows that the selected words look sensible" was not something we had checked in the paper. Fixed: the sentence now says what the paper measures (accuracy against share of text kept, kept words by sentiment class).
- Components: one chart with one highlight bar and one neutral bar; buttons with 4px radius, no pills or badges. Found: at 250% text on a phone the SVG chart was clipped inside its scroll region and the values were cut off. Fixed: the chart is now HTML bars with the label above each bar, so it wraps.
- Landing pages and heroes: question as the headline, one action ("Open a test sentence"), no badge, no centered stack. No sign found.
- Visuals: the only visual is the token strip from a real test sentence. No sign found.
- Motion: one user-started word cursor, no load animation, hidden under reduced motion. No sign found.
- Template look: wine accent and warm paper come from the movie-review world (cinema seat velvet), not a default. Hyphenation split words like "ex-tractor" in body text; turned off for paragraphs.

## Result

QA after the fixes: 39 of 39 checks pass (qa/qa-report.json). Earlier failing reports are in qa/history/.
