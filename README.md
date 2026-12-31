# Lexical entrainment in code-switched speech, with a language-mix control

An independent study of "Measuring Entrainment in Spontaneous Code-switched Speech" (Bhattacharya, Ding, Nguyen and Hirschberg, NAACL 2024, arXiv 2311.07703v2); not affiliated with or endorsed by its authors. Built by Harsh Kashyap.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/codeswitch-entrainment-control/)
- [GitHub repository](https://github.com/Harsh23Kashyap/codeswitch-entrainment-control)

The study reimplements the paper's lexical entrainment test (Section 5.1, Equation 1, five word classes) on the public Bangor Miami CHAT transcripts and adds one control the paper does not have. It works from the public text transcripts and free software only. The audio was not used, and nothing new was recorded.

## The question

The paper compares how similar partners' word use is with how similar each speaker is to non-partners on average. In this corpus a speaker's English share and the partner's correlate at Spearman 0.94 over 56 speakers, so part of that partner advantage could come from shared language choice. Does the advantage survive when the non-partners are matched to the partner's English share?

## The finding

- Against non-partners matched to the partner's English share (the 5 nearest by English share), partners keep a lexical advantage of 0.110 Equation 1 units on top-100 corpus words, 95% interval 0.049 to 0.171, over 28 of 28 evaluation conversations. It is positive in 25 of 28 conversations (t 3.72, df 27, p 0.00092, d_z 0.70). The sealed target, an interval above zero, is met.
- The paper's control beside it: against the mean over all 54 non-partners the same 28 conversations show 0.247, 95% interval 0.192 to 0.303. The matched advantage is 0.446 times that (Fieller 95% interval 0.213 to 0.684).
- Against the matched control the conversation-level 95% interval is above zero in 5 of 5 word classes. The matched advantage is smaller than the paper-style one in 4 of 5 classes; filled pauses are the exception (0.0049 against 0.0047).
- Both results carry two limits: the match uses English share only, and the cohort is 35 conversations, not the paper's 39.

Every number above is a claim in `claims.json` with its evidence pointers; `CLAIMS.md` is generated from it and `FINDINGS.md` gives the full write-up.

## What was reproduced, extended and built

- Reproduced (reimplementation, no author code or outputs exist): the paper-style lexical test. Its direction holds in 5 of 5 word classes. On the 56 evaluation speakers the speaker-level effect sizes are 0.77 to 1.06 times those implied by the paper's reported t values (an authored diagnostic that assumes 78 speaker-level pairs). On the 7-conversation development slice they were 0.39 to 0.51 times, inside the 0.5 to 2.0 band in 1 of 5 classes, so no effect-size reproduction is claimed.
- Extended and measured: the matched control above, sealed in `PROTOCOL.md` before the single evaluation run on 28 conversations (7 of the 35 were a development slice).
- Built: a static site (`website/`) with the paper's result and ours side by side, and an inspector for the 28 evaluation conversations: pick a conversation and a word class, rank by either control (matched non-partners or all non-partners), compare both speakers' evidence, play through the chart once (it pauses on hidden tabs and is skipped under reduced motion) and export the case as JSON. `website/tools/check_export.py` checks an export against the site data.

## Install and run

Every command runs from this folder. The scripts expect the corpus two folders up, in `../../cache/bangor-miami/`.

Environment (Python 3.13, numpy 2.3.5, scipy 1.18.1, pytest 9.0.1, locked by uv):

```
cd environment && uv sync --locked && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

The tests use synthetic transcripts. Data (2,100,251 bytes, 56 `.cha` files):

```
mkdir -p ../../cache/bangor-miami/unpacked
curl -fsSL -o ../../cache/bangor-miami/miami_chats.tar.gz http://bangortalk.org.uk/downloads/miami_chats.tar.gz
shasum -a 256 ../../cache/bangor-miami/miami_chats.tar.gz
tar -xzf ../../cache/bangor-miami/miami_chats.tar.gz -C ../../cache/bangor-miami/unpacked
```

The sha256 must be 74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68.

- Validator: `environment/.venv/bin/python -B validate/validate_eval.py <package copy>` recomputes the 28 evaluation conversations from the raw files and checks the saved outputs. It writes `results/extension-eval-validation.json` inside the folder it is given, so give it a copy. `codex-tasks.json` (step `validator-on-copy`) has the full command.
- Rerun: `scripts/run_eval.py` refuses to overwrite `results/eval/`, so a rerun goes into a fresh folder that holds the 8 sealed files and `results/freeze.json`, and `validate/compare_rerun.py` compares it under the protocol's tolerance. `codex-tasks.json` (step `fresh-rerun`) has the full command.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). `SITE_BASE` sets the base path at build time; the default is relative.

## Evidence labels

Each claim in `claims.json` carries one of four labels: `actual local execution` (ran here), `separately implemented local validation` (recomputed by `validate/validate_eval.py`, which shares no code with the producer), `clean rerun` (rerun in a fresh folder, results matched) and `authored diagnostic` (our own calculation about the paper's numbers). The site is `locally QA checked` (41 of 41 checks in `qa/qa-report.json`). Nothing is labelled `fresh reproduced` yet, and the site is `awaiting deployment`.

## Limits

- The match uses English share only, through the 5 nearest non-partners. The saved output does not record how close the matched non-partners' English share is to the partner's.
- If partners converge on English share itself, matching on it also removes some real entrainment; the test cannot tell this apart from shared language choice.
- 35 conversations, not the paper's 39: the paper's filter could not be recovered from the public transcripts.
- Tokens, spelling variants and word lists are this study's reading of the CHAT conventions. The validator rewrote those rules from the sealed code, so a convention misread the same way in both would not be caught.
- One corpus, lexical measures only. The paper's perplexity, acoustic-prosodic and code-switching strategy measures were not run.
- Speaker-level tests treat 56 clustered speakers as independent; the conversation (28) is the unit of the primary test.

## Licenses and credits

- Our code: MIT (`LICENSE`).
- Data: Bangor Miami corpus (Deuchar and Parafita Couto, 2011; doi:10.21415/T5J01D), GPLv3 or later, research and educational use. See `DATA_AND_LICENSES.md` for its use restrictions and for the terms of the derived files.
- Third-party tools and design guidance: `THIRD_PARTY_NOTICES.md`.
- Paper: Bhattacharya, Ding, Nguyen and Hirschberg, NAACL 2024 (https://arxiv.org/abs/2311.07703). It is cited, not redistributed.
