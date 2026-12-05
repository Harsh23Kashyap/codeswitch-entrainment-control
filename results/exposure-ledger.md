# Exposure ledger

What any agent saw before the seal. The evaluation cohort is the 28 conversations of the 35-conversation cohort that are not in the development slice.

| Date | Agent stage | What was seen | Evaluation outcomes seen |
|---|---|---|---|
| 2026-12-01 | Reader | Paper text and the reported Section 5.1 numbers; corpus archive hash; no transcript parsed | none |
| 2026-12-01 | Analyst and Engineer | Transcript structure of all 56 files: `@Participants` lines, speaker codes and utterance counts per code, language-tag inventory, per-file token counts by language for the 5 two-participant files without Spanish tokens; used to fix the cohort rule | none: no Equation 1 score, word-class count or test on any evaluation conversation |
| 2026-12-01 | Experimenter | Top-100 corpus word list over the named speakers of all 56 files (computed inside the development run as a feature list, not printed or inspected word by word) | none |
| 2026-12-01 | Experimenter | Development slice (7 conversations named in `results/dev/baseline-dev.json`): Equation 1 scores, paired t-tests, per-conversation calls, retained fraction R and its bootstrap, the mechanism correlation over development speaker pairs | development slice only |
| 2026-12-01 | Analyst, Engineer and Experimenter (resumed) | Rerun of the same development slice after the JSON fix (`results/dev-2/`); interval and power projections computed from the development per-speaker records only; tests run on synthetic transcripts | development slice only |
| 2026-12-01 | Experimenter (sealed run) | Evaluation cohort, 28 conversations and 56 speakers: Equation 1 scores against both controls, the primary endpoint and every secondary measure, written once to `results/eval/` at 17:24:30+0530 after the seal check passed | evaluation outcomes, after the seal |
