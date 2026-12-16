# Unintegrated full-mod validation draft

## Worktree state observed 2026-12-16

The working tree contains uncommitted changes to `scripts/f2checks.py` and `skill-build/tools/run_mod_scan.py`, plus an untracked `scripts/validate_mod.py`. These changes appear to add a warning when multiple scripts register the same hook, because CE and sfall call those scripts in opposite order.

## Review notes

- The hook-order finding is useful as a review prompt. It must not be reported as a definite behavioral bug without checking whether the scripts mutate shared state or their return values affect the result.
- `validate_mod.py` appears to duplicate `skill-build/tools/run_mod_scan.py`, while its docstring and example command still call it `run_mod_scan.py`.
- Its import path appears wrong when the file is installed at `.agents/skills/jookoi-fallout2-modder/scripts/validate_mod.py`: `HERE` is already the runtime `scripts/` directory, but the code appends another `.agents/skills/jookoi-fallout2-modder/scripts` path beneath `HERE.parent.parent`. That likely prevents importing `f2lib` and `f2checks`.
- The current `SKILL.md` and `setup-and-tools.md` do not route to or claim this draft as an available validator. Keep that status until the duplicate/tool boundary, installed path, CLI, report format, and validation limits are resolved.

No edits were made to these uncommitted code changes and no test or optimization run was performed. Preserve the files. Review and integrate this draft in the later full-mod validation work, following the owner's instruction to keep useful tooling rather than delete temporary-looking helpers.
