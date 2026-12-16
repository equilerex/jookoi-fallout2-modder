# SSL compiler reference notes

## Scope and evidence

This reference was split from `ssl-language.md` because the current router has distinct user goals for syntax questions and compiler/optimizer troubleshooting. It draws on the existing compiler diagnostics and command guidance in `ssl-language.md`, the tool configuration and checker limits in `setup-and-tools.md`, and the SSLC source checks recorded in phase 5/6 notes.

## Decisions

- `ssl-language.md` owns syntax, types, operators, preprocessing concepts, and language behavior.
- `ssl-compiler.md` owns compiler diagnostics, flags, optimization, output freshness, and the difference between compilation and runtime correctness.
- Keep `setup-and-tools.md` as the place for locating/configuring executables and running bundled scripts.
- Existing known evidence remains explicit: default optimization is `-O1`; optimizer stripping can remove procedures; `critical` and string-only calls do not keep a procedure; failed compilation can leave stale output; a successful compile does not prove engine support or runtime behavior.
- No validator, compile, skill test, or optimization run was performed for this documentation change, per owner direction.

## Remaining

- Confirm the root router and all references point to the split ownership without leaving compiler behavior orphaned.
- Include this file in the phase-7 reviewed commit and update the build plan.
