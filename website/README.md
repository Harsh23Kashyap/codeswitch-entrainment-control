# Study site

One static page: the paper's lexical entrainment test as we reimplemented it, our extension with a control matched on English share, and an inspector for the 28 evaluation conversations. Design decisions are in `UI-SPEC.md`; the design review is in `UNSLOP_REVIEW.md`.

- `npm ci && npm run build` runs `build/project_data.py` (writes `public/data.json` from the validated results only, and stops if a validation did not pass, an input hash changed or the per-conversation projection does not average back to the saved results), then builds `dist/`.
- `npm run check` runs `build/check_projection.py`, which compares every field of `dist/data.json` with `claims.json` and a fresh projection of `results/eval/extension-eval.json`.
- `python3 website/tools/check_export.py <export.json>` (from the package folder) checks a case exported from the inspector against `dist/data.json`.
- `claims-allow.txt` lists the structural numbers in the static pages that are not results: citation years, the arXiv identifier, the license version and the 404 status.
- `copy/` holds the static site copy before and after the humanizer pass; `factcheck.py` found every fact preserved.
- Base path: set `SITE_BASE` at build time; the default is relative (`./`).
