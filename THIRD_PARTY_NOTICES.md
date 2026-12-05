# Third-party notices

## Unslop (design guidance)

The site's design review followed Unslop by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed under Creative Commons Attribution 4.0 International (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). Its sign list (`skills/unslop/references/signs.md`) and checklist (`skills/unslop/SKILL.md`) were used as an audit list for `website/UNSLOP_REVIEW.md`. No Unslop code or text is copied into the site; the review paraphrases the signs it checked.

## Build tools (website/)

- Vite, MIT license. The built script in `website/dist/assets/` includes Vite's small module-preload helper, covered by the same MIT license (`website/node_modules/vite/LICENSE.md` after `npm ci`).
- TypeScript, Apache License 2.0, used for type checking only; none of its code ships in `website/dist/`.

## Python packages (environment/)

Pinned in `environment/pyproject.toml` and hashed in `environment/uv.lock`; installed by `uv sync --locked`, not redistributed here. numpy 2.3.5 (BSD 3-Clause), scipy 1.18.1 (BSD 3-Clause), pytest 9.0.1 (MIT), with pytest's dependencies iniconfig (MIT), pluggy (MIT), packaging (Apache 2.0 or BSD 2-Clause) and Pygments (BSD 2-Clause). Licenses read from each package's installed metadata on 2026-12-01.

## Data

The scores shown on the site are derived from the Bangor Miami corpus CHAT transcripts (http://bangortalk.org.uk/, Deuchar and Parafita Couto, 2011), licensed under the GNU General Public License version 3 or later, for research and educational use. The site shows speaker codes, file names and derived Equation 1 scores only; it reproduces no transcript text.
