# Unintegrated full-mod validation draft

## Worktree state observed 2026-12-16

The working tree contains uncommitted changes to `scripts/f2checks.py`, `skill-build/tools/run_mod_scan.py`, the root router and setup reference, plus `scripts/validate_mod.py`. These changes add a warning when multiple scripts register the same hook, because CE and sfall call those scripts in opposite order. The router and setup page now describe it as a compiled-script scan, with cross-file review still needed.

## Review notes

- The hook-order finding is useful as a review prompt. It must not be reported as a definite behavioral bug without checking whether the scripts mutate shared state or their return values affect the result.
- The first draft duplicated `skill-build/tools/run_mod_scan.py`, used a stale command name in its docstring, and constructed an incorrect import path. The current uncommitted version changes the import path to its own directory, uses `validate_mod.py` in the command, and adds a Markdown report option. These are code-inspection observations only.
- The runtime scan and build-time scanner still duplicate logic. Decide whether to share a library or keep separate entry points, while preserving the build tool for maintainers.
- The current `.md` report and the report limits have not been independently reviewed against every finding shape. The JSON summary shows whether `scripts.lst` and the language `.msg` directory were found, but the Markdown report does not currently list those input paths or clearly say when the related checks were skipped. Include skipped domains and inputs in the human-readable report.
- The tool and its Markdown report have not been executed against a fixture or a mod. No validation run was performed.
- The docs now route users to this as a compiled-script scan. Do not describe it as complete validation of every mod domain; prototype, map, GAM, AI, party, quest, and world-map links still need focused inspection and contextual AI review.

No edits were made to these uncommitted code changes and no test or optimization run was performed. Preserve the files. Before calling the scan verified, review the output semantics and run the owner's requested review cycle later. Keep the helper; do not delete it as a temporary duplicate.
