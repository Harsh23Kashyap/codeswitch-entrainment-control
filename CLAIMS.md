# Claims

Every sentence and number meant for the site or the email, with its evidence label and pointers. The machine-readable copy is claims.json; display_values there list each number as shown.

## C1

Against non-partners matched to the partner's English share, partners keep a lexical advantage of 0.110 Equation 1 units on top-100 corpus words, 95% interval 0.049 to 0.171, over 28 conversations.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/primary/mean; results/eval/extension-eval.json#/primary/lo; results/eval/extension-eval.json#/primary/hi; results/eval/extension-eval.json#/primary/n; results/extension-eval-validation.json#/passed

## C2

The matched advantage is positive in 25 of 28 conversations (t 3.72, df 27, p 0.00092, d_z 0.70).

- Label: separately implemented local validation
- Evidence: results/extension-run.json#/primary/conversations_positive; results/eval/extension-eval.json#/primary/t; results/eval/extension-eval.json#/primary/df; results/eval/extension-eval.json#/primary/p_two_sided; results/eval/extension-eval.json#/primary/d_z; results/extension-eval-validation.json#/passed

## C3

The sealed target was a 95% interval above zero, so the target is met and the advantage survives matching.

- Label: separately implemented local validation
- Evidence: results/extension-run.json#/primary/target_met; results/extension-run.json#/primary/decision; PROTOCOL.md

## C4

Against the paper's control, the mean over all 54 non-partners, the same 28 conversations show an advantage of 0.247, 95% interval 0.192 to 0.303.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/secondary/paper_style_advantage/mean; results/eval/extension-eval.json#/secondary/paper_style_advantage/lo; results/eval/extension-eval.json#/secondary/paper_style_advantage/hi; results/extension-eval-validation.json#/passed

## C5

The matched advantage is 0.446 times the paper-style advantage, Fieller 95% interval 0.213 to 0.684.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/secondary/retained_fraction_R/ratio; results/eval/extension-eval.json#/secondary/retained_fraction_R/lo; results/eval/extension-eval.json#/secondary/retained_fraction_R/hi; results/extension-eval-validation.json#/passed

## C6

Matched non-partners are 0.137 Equation 1 units more similar to the speaker than the average non-partner, 95% interval 0.071 to 0.203.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/secondary/control_gap_matched_minus_all/mean; results/eval/extension-eval.json#/secondary/control_gap_matched_minus_all/lo; results/eval/extension-eval.json#/secondary/control_gap_matched_minus_all/hi; results/extension-eval-validation.json#/passed

## C7

A speaker's English share and the partner's correlate at Spearman 0.94 over 56 speakers.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/eshare_partner_spearman; results/extension-eval-validation.json#/passed

## C8

Across 1,512 pairs of speakers from different conversations, English-share distance correlates with Equation 1 dissimilarity at Spearman rho 0.123 (p 1.6e-6, descriptive because pairs share speakers).

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/mechanism/rho; results/eval/extension-eval.json#/mechanism/p; results/eval/extension-eval.json#/mechanism/n_pairs; results/extension-eval-validation.json#/passed

## C9

Against the matched control the conversation-level 95% interval is above zero in 5 of 5 word classes.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/secondary/classes; results/extension-eval-validation.json#/passed

## C10

The matched advantage is smaller than the paper-style one in 4 of 5 classes; for filled pauses it is 0.0049 against 0.0047.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/secondary/classes/filled_pauses/conversation_level_matched_control/mean; results/eval/extension-eval.json#/secondary/classes/filled_pauses/conversation_level_paper_control/mean; results/eval/extension-eval.json#/secondary/classes

## C11

Under the paper's control, 27, 26, 24, 19 and 18 of 28 conversations entrain on top-100 corpus words, top-25 corpus words, top-25 words per conversation, filled pauses and affirmative cues; the paper reports 38 or 39 of 39.

- Label: separately implemented local validation
- Evidence: results/eval/extension-eval.json#/secondary/classes/top100_corpus/conversations_entraining; results/eval/extension-eval.json#/secondary/classes/top25_corpus/conversations_entraining; results/eval/extension-eval.json#/secondary/classes/top25_conv/conversations_entraining; results/eval/extension-eval.json#/secondary/classes/filled_pauses/conversations_entraining; results/eval/extension-eval.json#/secondary/classes/affirmative/conversations_entraining; BASELINE_FIDELITY.md

## C12

Paper-style speaker-level effect sizes on 56 speakers are 0.77 to 1.06 times the effect sizes implied by the paper's reported t values, inside the pre-stated 0.5 to 2.0 band in 5 of 5 classes.

- Label: authored diagnostic
- Evidence: results/eval/extension-eval.json#/secondary/classes; BASELINE_FIDELITY.md

## C13

On the 7-conversation development slice the same comparison gave 0.39 to 0.51 times the reported effect size, inside the band in 1 of 5 classes.

- Label: actual local execution
- Evidence: results/dev-2/baseline-dev.json; BASELINE_FIDELITY.md

## C14

This study uses 35 dyadic code-switched conversations from the public Bangor Miami transcripts, not the paper's 39, because the paper's filter could not be recovered.

- Label: actual local execution
- Evidence: results/eval/progress.jsonl; BASELINE_FIDELITY.md

## C15

A separately written validator recomputed all 28 evaluation conversations from the raw transcripts, passed 10 of 10 checks and rejected 8 of 8 planted corruptions.

- Label: separately implemented local validation
- Evidence: results/extension-eval-validation.json#/passed; results/extension-eval-validation.json#/corruption_tests

## C16

A clean rerun matched the first run on 1,359 floats (largest difference 0.0) and 547 exact values.

- Label: clean rerun
- Evidence: results/rerun.json#/matched; results/rerun.json#/counts_compared; results/rerun.json#/max_abs_float_difference
