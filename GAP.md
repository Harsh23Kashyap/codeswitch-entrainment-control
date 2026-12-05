# Gap

Paper: Bhattacharya, Ding, Nguyen and Hirschberg, "Measuring Entrainment in Spontaneous Code-switched Speech", NAACL 2024, arXiv 2311.07703v2. Quick depth: built from the sections read in full (READ_COVERAGE.json) and the development run in `results/dev-2/`.

## Demonstrated

- On 39 dyadic, code-switched conversations of the Bangor Miami corpus (Spanish and English, Miami bilinguals), partners are lexically more similar to each other than to non-partners on five word classes under Equation 1 of Nenkova, Gravano and Hirschberg (2008): top-100 corpus words t=19.2, top-25 corpus words t=18.6, top-25 words per conversation t=13.4, filled pauses t=8.84, affirmative cues t=8.26 (Section 5.1). 38 or 39 of 39 conversations entrain on each class.
- Assumptions: the non-partner control is the mean similarity to speakers of the other conversations, with no matching on any speaker property; Spanish and English words count in one word list; the per-conversation significance test and the t-test unit are not described (the reported p values fit 78 speaker-level pairs, an authored diagnostic from the reading stage).

## Reproducible here

- The lexical result: the CHAT transcripts are public (GPLv3 or later, research use), and Equation 1 plus paired t-tests run in about 3 s on one CPU core. The reimplementation lives in `src/entrain.py`; no author code exists.
- Our cohort rule yields 35 conversations, not 39. On a 7-conversation development slice the direction holds in 5 of 5 classes and the class ordering of t matches the paper, but the speaker-level effect size is 0.39 to 0.51 times the reported size (BASELINE_FIDELITY.md, verdict: discrepancy).
- Not reproducible in this budget: the perplexity measure (KenLM), the acoustic-prosodic measures (audio plus denoising) and the code-switching strategy measures (manual labels in a Drive folder with no stated license).

## Weakness

The control does not hold language mix fixed. In this corpus each speaker's share of English words varies widely, and partners share a language mix: on the development slice the Spearman correlation between a speaker's English share and the partner's is 0.79 (14 speakers). Language mix alone changes Equation 1 on a bilingual word list, because a mostly-English speaker and a mostly-Spanish speaker use almost disjoint sets of frequent words. Among non-partner pairs of the development slice, English-share distance correlates with Equation 1 dissimilarity on the top-100 list (Spearman rho 0.28 over 84 pairs; pairs share speakers, so the p value of 0.011 is descriptive only). So part of the partner advantage can come from partners talking in the same language rather than from adapting word use to each other, and the paper's test cannot separate the two.

## Prior work

Not searched (quick depth). The paper's own framing: its Limitations section names other operationalizations of entrainment (synchrony as in Reichel et al., the static versus dynamic framework of Wynn et al.) but no language-mix control. The method comes from Nenkova, Gravano and Hirschberg (ACL-08: HLT short papers), a monolingual setting where language mix cannot confound the control. Whether later work controls for language mix in code-switched entrainment is unknown here.

## Outcomes

- Useful: a partner advantage on top-100 corpus words remains when non-partners are matched to the partner's English share (95% interval above zero on 28 evaluation conversations). That says the paper's lexical entrainment is not only shared language choice.
- Also useful: the paper-style advantage is present on the evaluation cohort but the matched advantage is not shown (interval includes zero). That says the paper's lexical result cannot be told apart from shared language mix at this sample size, which is a reason to repeat it with a matched control.
- Tie: not reachable. At the projected precision a 90% interval cannot fit inside any margin small enough to mean "no advantage", so a null is reported as inconclusive, never as a tie.
- Failure: the paper-style advantage is absent on the evaluation cohort (interval includes zero), or the mechanism check fails (rho not above zero), in which case the matched control tests nothing and the result is reported as uninterpretable.
