# Ideas

Quick depth (Harsh, 1 Dec): two candidates were weighed, no literature search was run.

## Candidates

1. Language-mix-matched control (chosen). Keep Equation 1 and the five word classes, and add a second control: for each speaker, the mean similarity to the 5 non-partners whose English share is closest to the partner's. Compare the partner advantage against both controls on held-out conversations. Cost: seconds of CPU, transcripts only.
2. Language-split word lists. Compute Equation 1 separately on the top English words and the top Spanish words, renormalized within each language, so that the share of each language no longer enters the score. Cost: the same. Not chosen: it changes the measure itself, so a difference from the paper could come from the new lists as much as from language mix, and speakers with very few Spanish tokens (5 of the 40 two-participant files have none) give unstable within-language frequencies.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Nenkova, Gravano and Hirschberg (ACL-08: HLT short papers), the source of Equation 1 and of the partner against non-partner design, applied there to monolingual English dialogue with no language-mix question. The reproduced paper itself (arXiv 2311.07703v2) is the closest code-switched work met; it does not match its control on language mix. No claim is made that the matched control is new.

## Chosen hypothesis

Mechanism: partners share a language mix (development Spearman 0.79 between speaker and partner English share, 14 speakers), and language-mix distance predicts Equation 1 dissimilarity among non-partners (development rho 0.28, 84 pairs). So the paper's all-non-partner control includes speakers whose language mix differs from the partner's and makes the partner look more similar than word-level adaptation alone would.

Hypothesis: on the 28 evaluation conversations, a partner advantage on the top-100 corpus words remains when the control is restricted to non-partners matched to the partner's English share (primary endpoint above zero), and it is smaller than the advantage over the paper's control (secondary).

Outcomes that can be told apart (PROTOCOL.md):
- Survives matching: the 95% interval for the matched advantage lies above zero.
- Not shown to survive: the paper-style advantage is above zero but the matched advantage interval includes zero.
- Uninterpretable: the paper-style advantage interval includes zero, or the mechanism check gives rho of zero or below.

The first design took the retained fraction R (matched advantage over paper-style advantage) as primary. The discriminating-power check showed R cannot be resolved at 28 conversations (projected 95% half-width 0.29; a half-width of 0.20 would need 51 conversations), so R moved to the secondary measures before the seal.
