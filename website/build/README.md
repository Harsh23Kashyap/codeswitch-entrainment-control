# website/build

- `project_data.py`: writes `public/data.json` from the validated results only. It stops if a validation did not pass, if an input hash changed, or if the per-conversation projection does not average back to the saved results. `npm run build` runs it first. It needs the corpus archive in `../../cache/bangor-miami/`, because the validation record lists it as an input.
- `check_projection.py`: `npm run check`. Compares every projected field in `dist/data.json` with `claims.json` and with a fresh projection.
