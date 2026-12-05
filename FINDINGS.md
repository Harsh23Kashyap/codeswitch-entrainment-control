# Findings

Paper: Bhattacharya, Ding, Nguyen and Hirschberg, "Measuring Entrainment in Spontaneous Code-switched Speech", NAACL 2024 (arXiv 2311.07703v2), Section 5.1. Data: the public Bangor Miami CHAT transcripts (GPLv3 or later, research use), no audio. Quick depth. Evidence labels sit under each result.

## Primary result

Partners stay lexically closer to each other than to non-partners matched to the partner's English share. On top-100 corpus words the matched advantage averages 0.110 Equation 1 units over 28 of 28 evaluation conversations, 95% t interval 0.049 to 0.171 (df 27, t 3.72, p 0.00092, d_z 0.70). It is positive in 25 of 28 conversations. The sealed target was an interval above zero, so the target is met, and under the decision rule in PROTOCOL.md the advantage survives matching.

Labels: actual local execution, separately implemented local validation, clean rerun.

## The control beside it

Against the paper's control (the mean over all 54 non-partners) the same 28 conversations show an advantage of 0.247, 95% interval 0.192 to 0.303 (d_z 1.73). The matched advantage is 0.446 times that, Fieller 95% interval 0.213 to 0.684. The interval excludes 1, so the matched advantage is smaller, as the secondary prediction said. Matched non-partners are 0.137 Equation 1 units more similar to the speaker than the average non-partner (95% interval 0.071 to 0.203).

Matching matters because a speaker's English share and the partner's correlate at Spearman 0.94 (56 speakers). Across the 1,512 pairs of speakers from different evaluation conversations, English-share distance correlates with Equation 1 dissimilarity at rho 0.123 (p 1.6e-6; pairs share speakers, so this p value is descriptive).

Labels: actual local execution, separately implemented local validation, clean rerun.

## Other word classes

- Against the matched control the conversation-level 95% interval is above zero in 5 of 5 classes: top-100 corpus words 0.110 (0.049 to 0.171), top-25 corpus words 0.059 (0.023 to 0.095), top-25 words per conversation 0.046 (0.020 to 0.071), filled pauses 0.0049 (0.0028 to 0.0070), affirmative cues 0.0058 (0.0025 to 0.0092).
- The matched advantage is smaller than the paper-style one in 4 of 5 classes. Filled pauses are the exception: 0.0049 matched against 0.0047 paper-style.
- Under the paper's control, 27, 26, 24, 19 and 18 of 28 conversations entrain (top-100 corpus, top-25 corpus, top-25 per conversation, filled pauses, affirmative cues). The per-conversation rule is this study's own, because the paper does not describe its test. The paper reports 38 or 39 of 39 for each class.

## Comparison with the paper

- No author code or outputs are released, so this is a reimplementation. The cohort rule gives 35 dyadic code-switched conversations, not the paper's 39; the paper's filter could not be recovered from the public transcripts. 7 of the 35 were a development slice used before the seal, and 28 form the evaluation cohort.
- Paper-style speaker-level tests on 56 evaluation speakers, with 54 non-partners each, give effect sizes 0.77 to 1.06 times the d implied by the paper's reported t values (assuming 78 speaker-level pairs, an authored diagnostic). That is inside the pre-stated 0.5 to 2.0 band in 5 of 5 classes. Our speaker-level t values are 12.49, 12.54, 11.14, 7.93 and 6.02 against the reported 19.2, 18.6, 13.4, 8.84 and 8.26. The order across classes matches the paper's except that top-25 corpus words (12.54) edge out top-100 (12.49). These tests treat 56 clustered speakers as independent.
- The difference from the paper is in setup. The paper's control does not hold language mix fixed; this study adds one that does. The paper's direction holds under both controls.

## What failed

- The baseline on the 7-conversation development slice missed its size tolerance. Speaker-level d came out 0.39 to 0.51 times the reported d, inside the band in 1 of 5 classes, while the direction held in 5 of 5. BASELINE_FIDELITY.md records this as a discrepancy before the seal, and no effect-size reproduction is claimed.
- The first development run (results/dev/) exited 1 because json.dump cannot serialize a numpy integer. The fixed run is results/dev-2/. Both are kept.
- The first primary endpoint, the retained fraction R, could not be resolved at 28 conversations (projected Fieller half-width 0.29; a half-width of 0.20 needs 51). It became a secondary measure before the seal.
- The development rerun ran outside prt heavy. A first try through prt heavy waited 300 s for a slot and was stopped by its timeout before it started; the run itself takes about 3 s of CPU.
- The mean primary advantage, 0.110, is below the development estimate of 0.177 (7 conversations), while d_z rose from 0.58 to 0.70. PROTOCOL.md predicted a smaller mean from larger control pools (54 non-partners against 12). That cause is not tested.

## Limits

- The result clears the precision floor: PROTOCOL.md needs 25 conversations for 80% power at the development d_z of 0.58, and 28 are used. A tie was never reachable at this size (projected 90% half-width 0.098 against a 0.05 margin).
- Matching uses English share only, through the 5 nearest non-partners. No other speaker or conversation property is matched, and the saved output does not record how close the matched non-partners' English share is to the partner's.
- Tokens, spelling variants and word lists are this study's reading of the CHAT conventions. The validator rewrote those rules from the sealed code, so a convention misread the same way in both would not be caught.
- One corpus and lexical measures only.
- The conversation (28) is the unit of the primary test. Speaker-level tests treat 56 clustered speakers as independent.

## Checks

- Separately implemented local validation (validate/validate_eval.py, its own parser and statistics, no import of the producer code): 10 of 10 checks passed over all 28 evaluation conversations (56 speakers, 5 classes), and 8 of 8 planted corruptions were rejected. Recomputed primary 0.11019363711287185 against the saved 0.11019363711287182.
- Clean rerun (results/rerun.json): matched. 1,359 floats agree with largest difference 0.0, and 547 exact values agree. Only runtime_seconds differs (1.51 s against 1.02 s), and it is excluded by the protocol.
- Seal: 0 of 8 sealed files changed before the run. Input archive sha256 74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68.

## Unrun

- The paper's perplexity measure (KenLM), the acoustic-prosodic measures (audio plus denoising) and the code-switching strategy measures (manual labels in the authors' Drive release, license not stated). Out of scope at this depth; no command for them exists in the package.
- The paper's 39-conversation cohort: its filter is not recoverable from the public transcripts, so there is no command to run.
- A search for prior work on language-mix controls in code-switched entrainment: not done at quick depth.
