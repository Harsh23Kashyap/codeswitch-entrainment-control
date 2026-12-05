# Selection

Checked: 2026-12-01. Speed-first rule (Harsh, 1 Dec): shortlist at most 2 papers and take the first that passes the gate. No preliminary review file existed for this professor, so the shortlist came from her arXiv author listing (60 most recent entries, queried 2026-12-01). Papers that need GPU training, paid APIs, LLM inference at scale or private clinical speech were passed over at a glance.

## Candidate 1: Measuring Entrainment in Spontaneous Code-switched Speech

- Venue and year: NAACL 2024 (arXiv v2 comment: "camera-ready manuscript for NAACL 2024"); arXiv 2311.07703v2, 2024-03-27 source date
- Authors: Debasmita Bhattacharya, Siying Ding, Alayna Nguyen, Julia Hirschberg. The author block in the arXiv v2 LaTeX source lists all four under "Department of Computer Science, Columbia University", each with an email address (not copied here). Hirschberg is last (senior) author.
- Open-access URL: https://arxiv.org/abs/2311.07703v2
- Code: none released. The paper text and the arXiv source bundle contain no repository link. The only artifact link is a Google Drive folder with the authors' updated corpus (denoised audio and new annotations); the paper states no license for that folder, and it was not downloaded.
- Data: Bangor Miami corpus, 56 conversations, 35 hours, 242,475 transcribed words with word-level language tags (paper, Section 3). The CHAT transcripts download from http://bangortalk.org.uk/downloads/miami_chats.tar.gz (2,100,251 bytes, 56 .cha files). License, from the BangorTalk home page: "All the material on this website is being made available under the Free Software Foundation's General Public License v3 (or later)". The same page restricts use: no LLM training unless all training data are public, no biometric use or re-identification, no commercial application. TalkBank also hosts the corpus (doi:10.21415/T5J01D) and requires a citation.

### Feasibility gate (candidate 1)

| Check | Result | Evidence |
|---|---|---|
| Authorship | pass | Columbia CS author block in the arXiv v2 source; Hirschberg senior author |
| Access | pass | arXiv PDF and LaTeX source are public |
| Artifact | pass, by reimplementation | No code released. The primary experiment is Equation 1 (a word-frequency difference) plus paired t-tests, which needs only Python with pip packages (numpy, scipy). No compile step. |
| Data | pass | Public transcripts under GPLv3 or later; research use allowed; no new recordings needed |
| Compute fit | pass | Word counts over at most the 242,475-word corpus, restricted to 39 dyadic conversations; expected to take seconds on one CPU core (not yet run) |
| Scale | pass at full scale | The lexical experiment uses the whole 39-conversation subset; no scale-down needed |

Out of scope for the primary experiment: the perplexity measure (the paper used the KenLM toolkit, written in C++; prebuilt wheel availability not checked), the acoustic-prosodic measures (need 20 hours of audio and the authors' two-step denoising, one step of which uses Audacity's noise reduction tools) and the code-switching strategy measures (need the authors' manual I/A/O labels from the Drive release).

Primary experiment to reproduce: Section 5.1, lexical entrainment on five word classes, partner versus non-partner, paired t-tests. Reported: top-100 corpus words t=19.2, p=4.50e-31, 39 of 39 conversations entraining; affirmative cues t=8.26, p=3.21e-12, 39 of 39; top-25 corpus words t=18.6, p=3.14e-30, 38 of 39; top-25 words per conversation t=13.4, p=7.20e-22, 38 of 39; filled pauses t=8.84, p=2.42e-13, 38 of 39.

### Substance scores (candidate 1)

| Criterion | Score | Reason |
|---|---|---|
| Scientific value | 18 / 30 | The authors call it the first study of entrainment in spontaneous code-switched speech (Conclusion); 12 PDF pages including references and appendix; its lexical results confirm patterns already known from monolingual speech |
| Centrality | 22 / 25 | Senior-author paper. Equation 1 comes from her own earlier paper (Nenkova, Gravano and Hirschberg, ACL-08: HLT short papers), and the turn-level methods follow Levitan and Hirschberg (Interspeech 2011). Code-switching is listed on her lab home page. |
| Headroom | 15 / 20 | No code released; the unit behind the t-tests, the non-partner baseline, the dyad filter and the word-class spelling variants are underspecified, so a clean reimplementation tests whether the result depends on those choices |
| Scale invariance | 15 / 15 | Full-scale run on the laptop; nothing is shrunk |
| Application and fit | 7 / 10 | Transcript-only, CPU-only, pip tools, public data; the audio half of the paper stays out of reach in the time budget |
| Total | 77 / 100 | |

## Candidate 2 (shortlisted, not evaluated)

MultiPA: A Multi-task Speech Pronunciation Assessment Model for Open Response Scenarios (arXiv 2308.12490v2; arXiv comment "INTERSPEECH 2024"; authors Yu-Wen Chen, Zhou Yu, Julia Hirschberg). Not evaluated because candidate 1 passed the gate first. Its authorship, licenses and gate were not checked, so no claim is made about it.

## Chosen paper

Chosen paper: Measuring Entrainment in Spontaneous Code-switched Speech (arXiv 2311.07703v2, NAACL 2024). It is the first shortlisted paper that passed every gate check. Its primary experiment needs only the public transcripts and pip-installable Python, is expected to finish well under 30 minutes on a CPU (unrun), and needs no audio, model download or paid service.
