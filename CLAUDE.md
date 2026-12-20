# Find and Replace in Text TimelineFX

Autodesk Flame 2025+ Media Panel and Timeline plugin (Python 3.11,
PySide6). It finds and replaces text in Text TimelineFX on segments. It
follows the layout of `../continue-folder/` (see the `flame-script-refactor`
skill). Its sister script is `../find-replace-in-type/`.

## Running things

- Tests: `.venv/bin/python -m pytest -q` (`python` is not on PATH).
- Lint: `ruff check .` (ruff is installed globally, not in `.venv`).
- `flame` and the bundled PySide6 only import inside Flame, so
  `find_replace_in_text_fx.py` and the window/widget modules cannot be
  imported or run here. `tests/test_ttg.py` covers the model and
  `tests/test_version.py` the version; say so when a change touches
  anything they don't cover.

## Layout

All modules sit flat in the repo root, prefixed `find_replace_in_text_fx_`,
because Flame loads every `find_replace_in_text_fx*.py` from one folder.

- `find_replace_in_text_fx.py`: entry point and controller
  (`FindReplaceInTextFX`), the module-level segment filters, the Flame menu
  hooks, and `TITLE` / `VERSION_INFO` constants.
- Model: `_ttg` has no Qt or Flame imports and is fully tested. It encodes
  and decodes the text of a Text setup and replaces text in a setup.
- Window: `_window_main` (`WindowMain`). It emits Qt signals; the controller
  connects them and reads `find` / `replace`.
- Widgets: `_pyflame_button`, `_pyflame_colors`, `_pyflame_label`,
  `_pyflame_line_edit`, `_pyflame_window_message`,
  `_pyflame_window_mixin`, `_pyflame_window_progress` are copies of the
  pyflame-lib-knhn library (`../pyflame-lib-knhn/`, `master` branch), with
  only their imports renamed (`pyflame_window_mixin` →
  `find_replace_in_text_fx_pyflame_window_mixin`). Fix them there first,
  then copy across.

## Conventions

- Module and class names use the same word order: `<script>_<group>_<thing>`
  → `<Group><Thing>` (`window_main` → `WindowMain`, `pyflame_button` →
  `PyFlameButton`).
- Style is set in `pyproject.toml`: single quotes, Google docstrings, code
  lines ≤ 88, docstring lines ≤ 79.
- Rename files with `git mv`, never a plain move.

## The setup file

`save_setup(path)` / `load_setup(path)` take the path without the
`.ttg_node` extension; the file on disk has it appended. The setup is one
long XML line. Each text is stored as `<Text>84 65 67 79</Text>`, the
decimal character codes separated by spaces. Only the contents of the
`<Text>` elements may change; everything else must stay byte for byte.

## Leave as is

- The `find_replace_in_text_fx.py` module docstring is a fixed Flame script
  header and fails D205/D212/D415 (silenced with `noqa`). Don't reformat it.
- The version appears in that header, in `VERSION_INFO` and in
  `pyproject.toml`. Bump all three together, along with `Update Date`.
  `tests/test_version.py` checks they match.
- `FindReplaceInTextFX._windows` stays a dict keyed `'parent'`, `'main'`,
  `'progress'`.
- Hidden segments are skipped because they crash Flame.
