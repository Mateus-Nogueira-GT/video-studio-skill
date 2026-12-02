# Contributing

Thanks for helping! This project aims to be the most complete, trustworthy video skill for AI agents. Please
keep three promises: **works offline**, **original or permissively licensed**, **understandable by non-programmers**.

## Add something to the library (no Python needed)
Effects, transitions, looks, caption styles, sound effects, presets and motion templates are data files.
Format and examples: [references/extending.md](references/extending.md).

1. Add your file(s) under `library/…`.
2. Test: `python3 tests/smoke.py --only <id>` (renders it) and, for motion templates,
   `python3 tests/render_template.py <id> --size 1080x1920` + `--size 1920x1080` — look at the contact sheet.
3. Regenerate docs: `python3 scripts/build_library_docs.py`.
4. Open a pull request with a screenshot/GIF of the result.

## Add a workflow
`workflows/<name>.md` (goal, what to ask, recipe, steps, checklist) + a row in the `SKILL.md` router table + a
runnable example in `examples/projects/`. Keep `SKILL.md` short (it is loaded on every request).

## Add a tool to the catalog
Edit `catalog/tools.json` (verify license and last activity on GitHub; note model-weight licenses separately),
then `python3 scripts/build_catalog.py`. Mark small, high-quality projects as `hidden_gem`.

## Rules
- No copied code, footage, samples, fonts or LUTs unless the license allows redistribution (MIT/Apache/BSD/ISC/
  CC0/OFL) — and then record them in `THIRD_PARTY.md`. GPL/AGPL/non-commercial tools may be *called* as external
  programs and listed in the catalog, never vendored.
- Motion templates must be deterministic (pure function of time) and load nothing from the network.
- Engine code: Python standard library only (3.9+). Optional tools are detected at runtime, never required.
- User-facing errors must say what to do (`VSError(message, hint=...)`).
