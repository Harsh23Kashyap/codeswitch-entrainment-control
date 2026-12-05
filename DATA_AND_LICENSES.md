# Data and licenses

## Input data

- Bangor Miami corpus, CHAT transcripts: http://bangortalk.org.uk/downloads/miami_chats.tar.gz, 2,100,251 bytes, sha256 74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68, 56 `.cha` files. Accessed 2026-12-01.
- License, from the BangorTalk home page: GNU General Public License version 3 or later, for research and educational use. Stated restrictions: no LLM training unless all training data are public, no biometric use, no commercial application.
- Required citation (TalkBank BilingBank page, https://biling.talkbank.org/access/Bangor/Miami.html): Deuchar and Parafita Couto (2011), doi:10.21415/T5J01D.
- The corpus is not redistributed here. The scripts read it from `../../cache/bangor-miami/` after the download in `README.md`.
- No audio was downloaded and no new recordings were made.

## Files derived from the corpus

`results/` (scores, statistics, speaker codes, conversation file names), `website/public/data.json` and `website/dist/data.json` hold numbers computed from the transcripts. They reproduce no transcript text. Because they are derived from GPLv3-or-later data, they are offered under the same terms as the corpus (GPLv3 or later, research and educational use, with the restrictions above), not under the MIT license.

## Not used

- The authors' updated corpus on Google Drive (denoised audio, new annotations): license not stated, not downloaded.
- The paper's PDF and LaTeX source: arXiv non-exclusive distribution license 1.0. Kept privately for reading and cited, not redistributed.

## Our code

MIT (`LICENSE`): `src/`, `scripts/`, `tests/`, `validate/`, and the site source and build scripts in `website/`.

## Software

numpy 2.3.5 and scipy 1.18.1 (BSD 3-Clause), pytest 9.0.1 (MIT), Vite (MIT) and TypeScript (Apache License 2.0). They are installed from `environment/uv.lock` and `website/package-lock.json`, not redistributed. Details in `THIRD_PARTY_NOTICES.md`.
