# Environment

Python 3.13 with numpy 2.3.5, scipy 1.18.1 and pytest 9.0.1, pinned in `pyproject.toml` and hashed in `uv.lock`.

Setup on a fresh machine (needs uv; tested with uv 0.11.31):

```
cd environment
uv sync --locked
.venv/bin/python -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"
```

`uv sync --locked` fails if `uv.lock` does not match `pyproject.toml`, so the installed versions are the locked ones.

Data: download http://bangortalk.org.uk/downloads/miami_chats.tar.gz, check sha256 74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68, unpack it and point `MIAMI_DIR` at the folder holding the 56 `.cha` files (default: `../../cache/bangor-miami/unpacked/miami` relative to the package).

Tests, from the package root: `environment/.venv/bin/python -m pytest -q tests`.
