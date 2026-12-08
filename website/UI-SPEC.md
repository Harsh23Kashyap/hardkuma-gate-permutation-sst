# UI spec: HardKuma gate placement study

## Audience and job

A reader who knows NLP (the paper's authors, a reviewer, an admissions reader) and has a few minutes. The page answers one question: does the classifier depend on where the extractor put its gates, or only on how many gates it kept? It also lets the reader open a real test sentence, see what the extractor kept and what the shuffled control kept, and save that case as a checked file.

## Research object and visual direction

The object is a sentence from a movie review, cut into tokens, with a gate on each token that is shut, open, or partly open. The paper's Figure 5 counts kept words by their sentiment class. The page borrows that: a sentence laid out as a strip of word tiles, like a row of cinema seats with some occupied. The accent is a dark wine red taken from seat velvet. Character: exact, reading-room calm, a little warm.

## Type pairing

- Headings: Seravek, falling back to Avenir Next, then the system sans. Weight 500, never above 600.
- Text: Iowan Old Style, falling back to Palatino and Georgia. 17px base, line height 1.6.
- Figures and counts: Menlo with tabular figures, used only for numbers and token text in the strip.

## Palette and contrast

Declared in palette.json and checked with `prt contrast`. Light: ink #2b2422 on paper #f7f4f0, muted #5e5450, accent #672734. Dark: ink #ece6e1 on #1d1a19, muted #b7aca6, accent #e6a5b1. Hairlines at #d9d1ca (light) and #3e3836 (dark) are decoration, not text.

## Spacing

A 4px base with steps 8, 16, 24, 32, 48. Section headings sit 48px below the previous block and 8px above their text. Token tiles use 8px gaps.

## Layout archetype

Usher-strip split. First screen: the question, the finding with its denominator, the control result, one saved example sentence and one action ("Open a test sentence"). Below it: the paper (what it set out to do, its method in plain terms), what we reproduced and how close, the extension with the one chart, then the case bench. Methods, limits, evidence, sources and licenses sit in disclosures.

## Signature visualisation

The token strip. Each token is a tile in Menlo. A short wine tick under a tile marks a token whose own SST label is non-neutral. Beside the strip, two count rows: the extractor's kept tokens and the non-neutral share among them, and the same for the shuffled positions. The saved outputs hold counts per sentence, not per-token gate values, so the strip never claims which tile was kept; it says so in a note.

## The one chart

Paired accuracy on the 2210 test sentences: two horizontal bars (own gates, shuffled gates), drawn as inline SVG with values printed at the bar ends, plus the discordant split as text. One accent bar, one neutral bar.

## Control states

Buttons and the select are 44px tall with a 3px focus ring in the text color. Hover changes the surface one step; pressed shifts 1px down. Disabled is muted text, no fill. The selected case in the compare list carries the accent left border.

## Motion

One user-started playback walks a cursor across the token strip, one tile per 400ms, stops at the last tile, pauses on a hidden tab, and has Pause and Reset. Under reduced motion the Play button is hidden and the strip shows its end state.

## Copy tone

Plain sentences, numbers with denominators, no exclamation marks, sentence case labels. Each claim sits under a heading that names its own condition (test split, validation split, seed).

## References and the decision each informed

1. Bastings, Aziz and Titov (ACL 2019), Figure 5 (kept words by sentiment class): the tick under non-neutral words and the share rows beside the strip.
2. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent, no tracked uppercase labels, quiet chart with one highlight.
3. The /ui skill type and spacing scale: the 4px steps and the heading spacing above.
4. The SST paper's phrase-level sentiment labels: the tick under non-neutral tokens comes from the tree leaf labels.
