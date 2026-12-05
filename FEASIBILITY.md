# Feasibility

Checked 2026-12-01 on the laptop (macOS, Apple silicon). Evidence label: actual local execution for every preflight line below.

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 (Homebrew build) | already installed |
| CPython | 3.13.14 | uv-managed interpreter |
| numpy | 2.3.5 | PyPI wheel, pinned in `environment/pyproject.toml`, hashed in `environment/uv.lock` |
| scipy | 1.18.1 | as above |
| pytest | 9.0.1 | as above |

No compiler, GPU, model download, network service or paid API is used. KenLM is not installed; the perplexity measure is out of scope.

## Install commands

- First setup: `results/uv-setup.log` records a lock step (9 packages resolved) and a sync step that created `environment/.venv` and installed 7 packages. The exact command lines of that setup were not recorded.
- Preflight run on 2026-12-01 in `environment/`: `uv lock --check` (Resolved 9 packages, lockfile current) and `uv sync --locked` (Checked 7 packages). Imports report numpy 2.3.5, scipy 1.18.1, pytest 9.0.1.

## Lockfiles

- `environment/uv.lock`, sha256 b9c18c4831e176be72c275bbc0f197912aa31987f13abe188ca1020e61b16a42
- `environment/pyproject.toml`, sha256 331d9efd656af0be88a4ca352a5816cc5574ed62c5da6af7be4fe6963b97ac91

## Pinned inputs

| Input | Location | sha256 |
|---|---|---|
| Bangor Miami CHAT transcripts, http://bangortalk.org.uk/downloads/miami_chats.tar.gz | `cache/bangor-miami/miami_chats.tar.gz` (shared cache), unpacked to `cache/bangor-miami/unpacked/miami/` (56 .cha files) | 74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68 |

License: GPLv3 or later, research and educational use, no biometric use, no commercial application, no LLM training unless all training data are public (BangorTalk home page). This package only counts words.

## Preflight results

- Tests: `environment/.venv/bin/python -m pytest -q tests`: 13 passed in 1.16 s, synthetic transcripts only (no evaluation conversation is read by the tests).
- Development run: `scripts/dev_baseline.py` on 7 of 35 conversations, exit 0 in 3.2 s (`results/dev-2/`). The first attempt exited 1 on a JSON serialization error and is kept in `results/dev/`.
- Expected cost of the sealed run (unrun): about 3 s of CPU for 28 conversations, under 10 MB of output.
- Disk: package working data well under the 3 GB cap; the corpus archive is 2,100,251 bytes in the shared cache.
