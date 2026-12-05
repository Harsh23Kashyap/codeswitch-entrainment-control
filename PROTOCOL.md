# Protocol: lexical entrainment against a language-mix-matched control

## Status at registration

UNRUN; locally frozen. Registered 2026-12-01 and sealed with `python3 -m prt seal` (hashes in `results/freeze.json`). Before the seal only the 7 development conversations were scored (`results/exposure-ledger.md`). No evaluation conversation has an Equation 1 score.

## Question

In spontaneous Spanish-English code-switched dialogue, does the lexical entrainment reported in arXiv 2311.07703v2 (Section 5.1) remain when the non-partner control is matched to the partner's language mix?

## Hypothesis

Partners share a language mix, and language-mix distance predicts Equation 1 dissimilarity, so part of the paper-style partner advantage comes from shared language choice. Prediction: on the 28 evaluation conversations a partner advantage on the top-100 corpus words remains against the matched control (primary), and it is smaller than the advantage against the paper's control (secondary).

## Data

Bangor Miami CHAT transcripts, http://bangortalk.org.uk/downloads/miami_chats.tar.gz, sha256 74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68, 56 .cha files, GPLv3 or later, research use. Only the main tiers of named participants are read (speaker codes starting with OS are dropped). No audio and no new recordings.

## Evaluation cohort

- Cohort rule (`dyadic_cohort` in `src/entrain.py`): exactly two named participants, both with tokens, at least one utterance mixing English and Spanish tokens. It yields 35 conversations; the runner refuses to start on any other count.
- Split rule (`split_dev_eval`): order the 35 names by sha256 of the name; the first 7 are the development slice (herring11, herring15, herring17, sastre10, sastre4, sastre8, zeledon6), used before the seal; the other 28 are the evaluation cohort (56 speakers).
- Smallest cohort that clears the precision floor (Analysis plan): 25 conversations. All 28 are used, because each speaker's control pool is the other evaluation conversations, so dropping conversations would also shrink every pool, and the split rule was recorded before the development run.

## Methods

- Tokens, spelling variants and word classes exactly as in `src/entrain.py` (sealed): top-100 and top-25 corpus words over the named speakers of all 56 transcripts, top-25 words of the target speaker's own conversation, the appendix lists of affirmative cues and filled pauses.
- Equation 1: entr(A, B) = minus the sum over words w in the class of |count_A(w)/N_A minus count_B(w)/N_B|.
- English share of a speaker: English-tagged tokens over English plus Spanish tokens.
- Runner: `scripts/run_eval.py`. It checks the seal, refuses to overwrite `results/eval/`, writes `extension-eval.json` and `progress.jsonl`.
- Mechanism check: Spearman rho between English-share distance and Equation 1 dissimilarity on the top-100 list over all pairs of evaluation speakers from different conversations (1,512 pairs). Predicted rho above 0.

## Control

Strongest equally informed control: for each speaker, the mean Equation 1 score against the 5 non-partners (from the other 27 evaluation conversations) whose English share is closest to the partner's, ties broken by conversation name and speaker code. The paper's control, the mean over all 54 non-partners, is computed alongside.

## Primary endpoint

Matched advantage on top-100 corpus words: per conversation, the partner score minus the mean of the two speakers' matched-control scores; the endpoint is its mean over the 28 evaluation conversations. Numerical target: the 95% t interval (df 27) lies above zero. Development estimate: 0.177 Equation 1 units, d_z 0.58 (7 conversations, t 1.54, p 0.17).

## Analysis plan

- Independent unit: the conversation (28). The two speakers of a conversation share one partner score, so speaker-level tests (56 speakers) are secondary and treated as clustered.
- Method: one-sample t-test of the 28 matched advantages against zero, two-sided alpha 0.05, 95% interval. No resampling, so no seed; the runner is deterministic.
- Discriminating-power check (authored diagnostic on the development slice, `results/dev-2/baseline-dev.json`):
  - Paper's ordering: the partner mean exceeds the non-partner mean in 5 of 5 classes, and the order of t across the five classes matches the paper's. At 28 conversations the paper-style advantage (development d_z 0.92) has a projected power of 0.997.
  - First primary endpoint, the retained fraction R: development estimate 0.83, cluster bootstrap 95% interval -0.04 to 1.16 (10,000 resamples, seed 20261201, SE 1.60), Fieller interval unbounded at 7 conversations. Projected Fieller half-width at 28 conversations: 0.29; a half-width of 0.20 needs 51 conversations, more than the cohort holds. R cannot be resolved, so it was moved to the secondary measures before the seal.
  - New primary endpoint: projected SE 0.057 at 28 conversations (development SD 0.303), 95% half-width 0.118.
- Minimum detectable effect and sample size: precision floor = at least 80% power at the development d_z of 0.58 (noncentral t, two-sided alpha 0.05). Power is 0.80 at 25 conversations and 0.85 at 28. Minimum detectable effect at 28 conversations with 80% power: d_z 0.55, or 0.166 Equation 1 units.
- Discordant-pair floor: not applicable to a continuous paired difference; the count of conversations with a positive matched advantage is reported with the endpoint.
- Equivalence margin for a tie: plus or minus 0.05 Equation 1 units (about a quarter of the development paper-style advantage of 0.213). A tie needs the 90% interval inside the margin; its projected half-width is 0.098, so a tie cannot be declared at this cohort size and a null is reported as inconclusive.
- Decisions: survives matching when the 95% interval lies above zero; not shown to survive when the paper-style advantage interval lies above zero and the matched interval includes zero (inconclusive); uninterpretable when the paper-style interval includes zero or the mechanism rho is 0 or below. A matched interval entirely below zero is reported as a reversal.
- Caveat stated now: development control pools held 12 non-partners, evaluation pools hold 54, so matches will be closer and the matched advantage may be smaller than the development estimate the power figure assumes.

## Secondary measures

- R, the matched advantage over the paper-style advantage, with Fieller's 95% interval (descriptive; expected half-width near 0.29).
- Control gap: matched-control score minus paper-control score per conversation, mean and 95% interval (development estimate 0.036, SD 0.118).
- For all five classes: speaker-level paired t-tests against both controls and conversation-level intervals against both controls; per-conversation entraining counts under `entraining_conversation`.
- Paper-style speaker-level d on 56 speakers with 54 non-partners each, against the reported d, as a second look at the baseline discrepancy (BASELINE_FIDELITY.md).
- Spearman correlation between speaker and partner English share.

## Costs

About 3 s of CPU on one core, under 10 MB of output, no network, no GPU, no paid service. Run through `prt heavy`.

## Rerun tolerance

A clean rerun with the same lockfile, sealed files and input archive must reproduce every count exactly and every float in `extension-eval.json` to within 1e-12 absolute (summation order on another machine is the only allowed source of difference).

## Failure handling

- The runner refuses to start when `results/freeze.json` is missing, any sealed file has changed, `results/eval/` exists, or the cohort is not 35 conversations; a refusal changes nothing.
- A crash leaves `results/eval/` with its partial output and `progress.jsonl`; it is kept. Any fix goes into `AMENDMENT-1.md` with a new run directory, and the original seal record stays.
- The development attempts in `results/dev/` (exit 1) and `results/dev-2/` (exit 0) are kept unchanged.

## Validation scope

A separately implemented validator in `validate/` (later stage, unrun) will parse the raw .cha files with its own code, without importing `src/entrain.py`, and recompute the partner score, both controls and the matched advantage for at least 3 evaluation conversations, plus the primary mean from the saved per-speaker records. It will not check the paper's numbers or the acoustic, perplexity or strategy results.

## Unrun

- The sealed evaluation run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_eval.py`
- The validator and the clean rerun (later stages).
- Out of scope: the perplexity measure (KenLM), the acoustic-prosodic measures and the code-switching strategy measures.
