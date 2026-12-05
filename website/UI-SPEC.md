# UI spec: lexical entrainment with a language-mix control

Written before any page code. Every number on the page comes from `claims.json` (claim sentences and display values, copied into `data.json` by `build/project_data.py`) or, for one conversation at a time in the inspector, from the validated per-speaker records in `results/eval/extension-eval.json`, which the projection check compares back field by field.

## Audience and job

- A speech and language researcher who knows entrainment work and wants to see, in under a minute, what the paper measured, whether our reimplementation got near it, and what changes when the comparison speakers use as much English as the partner.
- Job on the first screen: read the question, the paper's result, our matched result with its denominator (28 evaluation conversations) and the paper-style control beside it, see one saved conversation, and take one action (open that conversation in the inspector).
- Job in the inspector: pick a real conversation and word class, see both speakers' saved scores against the partner, the matched non-partners and all non-partners, compare the two controls, and export a case record that `tools/check_export.py` accepts.

## Direction

- Product: a study page that asks whether Miami English and Spanish conversation partners still sound alike once the comparison speakers are matched on language mix.
- Character: exact, conversational, bilingual.
- World: the CHAT transcript sheet of the Bangor Miami corpus: a speaker code such as `*CHL:` in a fixed left column, the utterance to its right, language tags such as `@s:spa` inline.
- Moment: the measured chart, one row per evaluation conversation, two marks per row.
- Signature: the speaker-code gutter. Every speaker appears as its CHAT code in Monaco, with a short tick on a 0 to 1 English-share ruler.

## Type pairing

- PT Sans for headings and text (400 for body and headings, 700 only for the two figures that lead each result). It carries Spanish accents and stays readable at 250% text.
- Monaco for CHAT speaker codes, file names and figures in the inspector, with `font-variant-numeric: tabular-nums` wherever figures line up.
- Fallbacks: `"PT Sans", "Segoe UI", system-ui, sans-serif` and `Monaco, "Cascadia Mono", "DejaVu Sans Mono", monospace`.
- Scale (1.25 ratio from 1rem): 0.8, 1, 1.25, 1.563, 1.953, 2.441 rem. Headings 1.15 line height, body 1.55.

## Palette with contrast

Cool paper neutral rather than cream, so the amber does not read as the cream, serif and terracotta default. One accent, used for the matched-control mark, the selected row and the focus ring.

| Role | Light | Dark | Contrast (light / dark) |
| --- | --- | --- | --- |
| page | #f5f6f3 | #151918 | |
| surface | #ffffff | #1d2220 | |
| ink text on page | #1c2220 | #e8ebe9 | 14.9 / 14.77 |
| muted text on page | #4b5550 | #a7b0ab | 7.13 / 7.97 |
| accent ink (links, button fill) on page | #8a4808 | #eba868 | 6.43 / 8.73 |
| accent mark (matched control) on surface | #b86614 | #e0954a | 4.24 / 6.58 (UI, needs 3.0) |
| axis and paper-control mark on surface | #6b7570 | #8d9792 | 4.77 / 5.36 (UI, needs 3.0) |
| button label on accent ink | #ffffff | #151918 | 6.97 / 8.73 |

All 24 declared pairs are in `palette.json`; `python3 -m prt contrast website/palette.json` passes all 24. Registry accent #b86614, claimed with `prt registry-claim` (no entry in its window within CIEDE2000 15).

## Spacing

4px base, steps 4, 8, 12, 16, 24, 32, 48, 64. Section gap 48, card padding 24, list row gap 8, heading bottom margin 8. Content measure 68ch for prose; the first screen and inspector use a two-column grid that becomes one column below 60rem or at large text.

## Layout archetype

Transcript sheet. The first screen is a split: question and results on the left, one saved conversation drawn in the speaker-code gutter style on the right. Below it, in order: the paper half (what it set out to do, the method in plain terms, how close we came), our half (the matched control, the one measured chart, comparing the two controls), the inspector (the one application view), then disclosures for methods and limits, evidence and checks, sources and licenses. Every claim sits under a heading that names its own setting: paper control, matched control, development slice or checks.

## Signature visualisation

The measured chart: 28 rows, one per evaluation conversation, labelled with the CHAT file name in Monaco. Each row has a filled accent dot for the advantage over matched non-partners and an open grey ring for the advantage over all non-partners, joined by a hairline, with an ink zero rule. Rows sort by the matched advantage. The selected conversation's row carries a light accent band. Units: Equation 1 units on top-100 corpus words. The axis ticks are structural and listed in `claims-allow.txt`.

## Control states

- Loading: `#status` with `aria-busy="true"` and the text "Loading saved results".
- Error: `#error` explains that the saved results could not be loaded and offers a Retry button; Retry reruns the load.
- Inspector controls: native `select` for conversation and word class, a two-option radio group for the control used in the summary line, buttons for Play, Pause and Export. Focus ring 3px accent ink with 2px offset. Disabled Pause while nothing plays.
- Storage: the chosen conversation, class and control persist through `prefs.ts`, which falls back to defaults when storage is denied or corrupt.

## Motion

One user-started playback: Play steps the inspector through the 28 conversations in chart order, 900 ms per step, then stops. Pause stops it, a hidden tab pauses it, and under reduced motion the Play control is hidden and the static chart stays. No other animation; no hover scale.

## Copy tone

Plain declarative sentences, sentence case, no exclamation marks, no trailing periods on buttons and labels. Claims are quoted from `claims.json` without edits. Each figure keeps its denominator. The differing results are framed as a difference in setup (which non-partners form the control), not as a contradiction of the paper.

## References used

1. Bangor Miami transcript `herring1.cha` (read from the cache): the `*CHL:` speaker code column and the `@s:spa` tags set the speaker-code gutter and the Monaco codes.
2. Bhattacharya, Ding, Nguyen and Hirschberg, NAACL 2024, arXiv 2311.07703v2, Section 5.1 and Equation 1: set the chart units and the two-control framing (partner against non-partners).
3. Unslop, `signs.md` and `SKILL.md` by Damir Sokolovsky (CC BY 4.0, commit 620163e): one accent used where it means something, no uppercase tracked labels, no gradients or glows, the audit list in `UNSLOP_REVIEW.md`.
4. The /ui skill's type and spacing scales and its banned default palettes: the 1.25 type ratio, the spacing steps, and the move away from cream paper to a cool neutral.
5. The toolkit site starter README: `.stack-grid`, `.pair-list` and `.scroll-region` so the inspector and chart hold at 200% and 250% text.
