# Unslop review

Method: Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), `signs.md` group by group and the closing checklist, applied to the built page. Screenshots opened as images: 3 of 3 allowed, all from the second QA run (41 of 41 checks passed): `qa/screenshots/desktop-home.png`, `qa/screenshots/tablet-text-200.png` and `qa/screenshots/phone-text-250.png`.

## Direction

- Product: a study page asking whether Miami English and Spanish conversation partners still sound alike once the comparison speakers are matched on language mix.
- Character: exact, conversational, bilingual.
- World: the CHAT transcript sheet of the Bangor Miami corpus, with speaker codes in a fixed column.
- Moment: the measured chart, 28 rows with two marks each.
- Signature: the speaker-code gutter, `*AAR:` in Monaco with a tick on a 0 to 1 English-share ruler.

## Audit, by group

| Group | Found, and where | Fix |
| --- | --- | --- |
| Surfaces and color | No gradients, glows, blobs or glass. The accent ink also coloured every disclosure summary, so the chrome competed with the chart. | Summaries now use the ink colour; the accent stays on the matched-control marks, the share ticks, the selected chart row, the two primary buttons and the summary chevrons. |
| Type | Headings at 400, sentence case, no tracked uppercase, no italic. Body text was auto-hyphenated, which split words such as non-partners and entrainment across lines at 200% text. | `hyphens: manual` on paragraphs, list items and values. Token counts now use thousands separators (3,881), matching the 1,512 and 1,359 in the claims. |
| Icons | No emoji or icon set; the disclosures had lost their marker when the summaries became flex rows. | A two-stroke chevron in accent ink, rotated when open, no animation. |
| Spacing | Steps on the 4px scale; one card padding (24) and one section gap (48). Nothing to change. | None. |
| Copy | No greeting, hype or exclamation marks. One meta phrase ("in plain terms") and one awkward relative clause in the paper's method paragraph. | Rewritten in the humanizer pass; `factcheck.py` found every fact preserved. |
| Components | Every claim carried a bordered evidence pill, about 16 small boxes down the page. | The label is now quiet mono text after the claim, no border. |
| Charts | One chart, two series, muted grid, mono labels, one highlight colour. On the desktop screenshot the chart was wider than its column (40rem minimum against a 536px column), so the 0.8 tick and the sastre13 matched dot sat in the scrolled-off part. | Chart drawn at 540 units with a 32rem minimum, labels raised from 11 to 12 units. Measured afterwards in Chrome: at 1440px the chart is 536px wide in a 536px region (no scroll, labels about 12px); at 200% text on a 768px tablet it is 1,024px in a 720px region and at 250% on a 390px phone 1,280px in a 342px region, both scrolling inside the named region with labels about 23px and 28px. |
| Landing and hero | Asymmetric split, one primary action, a real saved conversation as the visual. Nothing stacked and centred. | None. |
| Visuals | No stock or decorative imagery. | None. |
| Motion | One user-started, finite playback; no hover scale or entrance animation. | None. |
| Right to left | Not applicable: the page is English with Spanish words in data only. | None. |
| Template look | Cool paper neutral rather than the cream, serif and terracotta default; the speaker-code gutter and the chart are specific to these transcripts. | None. |

## Checklist

- Direction written and followed: yes.
- 4px spacing scale, equal sizes for equal things: yes.
- One tinted neutral ramp, three text roles, one accent with contrast: yes (24 of 24 declared pairs pass `prt contrast`).
- No gradients, glows, coloured shadows or emoji: yes.
- Weights: 400 for text and headings, 700 for the small lead headings, the h4 and the disclosure summaries. Unslop's checklist asks for 400 to 600; PT Sans has no 500 or 600, so 700 stays on those short labels. No uppercase tracked labels, no italic.
- No exclamation marks or trailing periods on buttons: yes.
- Numbers in one format with tabular figures in the inspector: yes after the token-count fix.
- First screen composed as a whole: yes on desktop; on tablet and phone it stacks into one column.
- No looping or bouncy motion: yes.
- Template check: swapping in another study's name would leave CHAT speaker codes and an English-share ruler that only fit this corpus.

## Reruns and limits

- QA: first run 38 of 41 (three large-text failures: an off-screen status line counted as squeezed text, the inspector selects overflowing at 250%, and the heading at 250% on a phone). Fixed and rerun: 41 of 41. After the fixes above, the final run (`qa/qa-report.json`) passed 41 of 41, with Lighthouse localhost lab 100 performance and 100 accessibility on mobile and desktop, CLS 0.
- The three screenshots predate the fixes in this review; the final run's screenshots were not opened, to stay within the 3-image limit. The phone 250% screenshot is 390 by 30,066 pixels and displayed at 26 pixels wide, so it could not be read by eye. Its readability rests on the QA runner's checks (no horizontal overflow, no text block narrower than 4 times its font size), which passed in the final run. A full-size look is listed as unrun.
