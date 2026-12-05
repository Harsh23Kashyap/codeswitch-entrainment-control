# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict is appended after the run.

## Reported

Section 5.1 of arXiv 2311.07703v2 (numbers read from the LaTeX source): lexical entrainment under Equation 1, partner score against mean non-partner score, paired t-tests, 39 dyadic code-switched conversations.

| Word class | t | p | Conversations entraining | d implied at 78 speakers (t / sqrt 78) |
|---|---|---|---|---|
| Top-100 corpus words | 19.2 | 4.50e-31 | 39 of 39 | 2.17 |
| Top-25 corpus words | 18.6 | 3.14e-30 | 38 of 39 | 2.11 |
| Top-25 words per conversation | 13.4 | 7.20e-22 | 38 of 39 | 1.52 |
| Filled pauses | 8.84 | 2.42e-13 | 38 of 39 | 1.00 |
| Affirmative cues | 8.26 | 3.21e-12 | 39 of 39 | 0.94 |

The reported p values match a two-sided test with 77 degrees of freedom (authored diagnostic, reading stage), so the d column assumes 78 speaker-level pairs.

## Ours

- No code or outputs are released, so this is a reimplementation run on a development slice only: 7 of the 35 conversations in our cohort, 14 speakers. The other 28 conversations form the evaluation cohort and get no entrainment score before the seal.
- Cohort rule (`src/entrain.py`, `dyadic_cohort`): exactly two named participants in `@Participants` (codes starting with OS are non-participants and their utterances are dropped), both speakers have tokens, and at least one utterance mixes English and Spanish tokens. The public transcripts give 40 two-participant files; 5 of them have no Spanish-tagged token, which leaves 35, not the paper's 39. The paper's filter could not be recovered from the public transcripts.
- Development slice rule: order the 35 names by sha256 of the name and take the first 7.
- Tokens: CHAT main tier, bullets, bracket codes, pauses, fragments (`&`), unintelligible codes and punctuation removed; retraced words kept; parenthesized letters restored (`boo(k)` to `book`); lowercased. Cue and filler spellings: the appendix lists plus the variant table in `src/entrain.py` and final-letter lengthening (`mmm` to `mm`).
- Top-100 and top-25 corpus lists: computed over the named speakers of all 56 transcripts. Top-25 per conversation: the target speaker's own conversation list, used for partner and non-partner alike.
- Non-partner control: every speaker in the other conversations of the same slice (12 per speaker on the development slice, against 76 in the paper's setting).
- Tests: paired t-test over 14 speaker-level pairs (the paper's apparent unit) and over 7 conversation-level pairs (mean of the two speakers' non-partner means).

## Tolerance

Stated before running:

1. Direction: the mean partner score exceeds the mean non-partner score in all 5 word classes at the speaker level.
2. Size: for at least 4 of the 5 classes, our speaker-level d (t / sqrt 14) falls between 0.5 and 2.0 times the reported d in the table above.
3. Within tolerance when 1 and 2 both hold. Otherwise the result is a discrepancy and the design is reconsidered before the seal.

Conversation counts entraining (per-conversation rule in `entraining_conversation`) and the order of t values across classes are reported but not part of the tolerance, because the paper does not describe its per-conversation test and 7 conversations cannot order five classes reliably.

## Verdict

Filled 2026-12-01 after the development run. Evidence label: actual local execution, development slice only (7 of 35 conversations, 14 speakers, 12 non-partners per speaker).

Runs: the first attempt (`results/dev/`, log and receipt kept) wrote a truncated JSON and exited 1 on a numpy integer that `json` cannot serialize; nothing was computed differently. The fix casts the per-conversation count to `int`, and the rerun went to `results/dev-2/` (exit 0, 3.2 s, receipt `results/dev-2/receipt-baseline-dev.json.gz`, input archive sha256 74b74458...1bece68).

| Word class | Our t (df 13) | Our d | Reported d | Ours / reported | Conversations entraining (of 7) |
|---|---|---|---|---|---|
| Top-100 corpus words | 3.51 | 0.94 | 2.17 | 0.43 | 5 |
| Top-25 corpus words | 3.38 | 0.90 | 2.11 | 0.43 | 5 |
| Top-25 words per conversation | 2.20 | 0.59 | 1.52 | 0.39 | 5 |
| Filled pauses | 1.89 | 0.51 | 1.00 | 0.51 | 4 |
| Affirmative cues | 1.37 | 0.37 | 0.94 | 0.39 | 2 |

- Rule 1 (direction): holds, the partner mean exceeds the non-partner mean in 5 of 5 classes.
- Rule 2 (size): fails. Only filled pauses (0.51 times) falls inside the 0.5 to 2.0 band; the other 4 classes sit at 0.39 to 0.43 times the reported d.
- Not part of the tolerance: our t values fall in the same order across the five classes as the paper's (top-100, top-25 corpus, top-25 per conversation, filled pauses, affirmative cues). Conversation-level tests (df 6) give t from 1.15 to 2.44.

Verdict: discrepancy. The direction and the class ordering reproduce; the effect size is about 0.4 times the reported size in 4 of 5 classes. Candidate causes, none tested: 12 non-partners per speaker here against 76 in the paper, 35 conversations against 39 (the paper's filter is not recoverable), and our spelling-variant table. With 14 speakers, the 95% interval on a d near 0.9 is roughly 0.3 to 1.6, so the gap is larger than small-sample noise alone would suggest for the two top-word classes.

Decision before the seal: the extension compares two controls computed by the same code on the same speakers, so it does not depend on matching the paper's absolute effect size, and it goes ahead. No reproduction of the paper's effect size is claimed. The sealed run reports the paper-style speaker-level test on 56 evaluation speakers with 54 non-partners each, which is closer to the paper's setting, as a secondary measure of the gap. The discriminating-power check (PROTOCOL.md, Analysis plan) also changed the primary endpoint before the seal.
