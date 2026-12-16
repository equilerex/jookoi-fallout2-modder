# Bugs in our own tools and what they touched

A bug in a checker can create false findings or hide real ones. Every bug found in a script of this repo gets a row here, and stays open until everything the script produced before the fix has been checked again.

Routine:

1. Fix the bug and add a test that fails without the fix.
2. List what the old version produced: findings, references, tables, notes.
3. Rerun the script on the same input and compare. Look in both directions: results that disappear and results that are new.
4. Confirm what is reported to other projects with a second method that shares no code with the fixed script (`skill-build/recheck/`).
5. Correct the documents, then close the row.

| Found | Bug | Could cause | Checked again | Result | State |
|---|---|---|---|---|---|
| 2026-12-15 | `f2checks.py` read every external variable name as "?", so two different names compared equal | hidden differences in the decompile and recompile comparison | full rerun over 1227 Mutants Rising scripts | nothing was hidden | closed |
| 2026-12-15 | `decompile.py` took GVAR numbers from the comments in the `.gam` file, not from the position | wrong names for variables 102 to 129 in `.names.json` files | every GVAR name with a number in `findings/`, the references, the glossary and the notes compared with the position | no document affected | closed |
| 2026-12-15 | `decompile.py` did not subtract 100 from ids in `scrname.msg` | wrong script names in `.names.json` files | `project-mutants-rising-scripts.tsv` takes its descriptions from `scripts.lst`, not from `scrname.msg`. Findings name scripts by file | no finding or table affected | closed |
| 2026-12-15 | `api-index.tsv` showed `scr_return` without its argument. The override file could not change arguments | `check_ssl.py` and the references could teach a wrong call | index generated again, only that row changed | corrected | closed |
| 2026-12-16 | `api-index.tsv` had wrong argument counts for 8 functions and wrong return types for 15, taken from the script editor's list | `check_ssl.py` lost track inside scripts that use them and skipped message ids. References could teach wrong calls | all functions tested with `tools/check_signatures.py`. Full scan of Mutants Rising for both engines, old and new compared | 146 scripts are now read completely. No new and no vanished errors | closed |
| 2026-12-16 | `parse_msg` stopped its scan after a nonnumeric ID or stray closing brace, hiding later message-file issues; a swallowed next entry could be treated as text | later `.msg` defects were omitted, and the report did not explain how to safely finish validation after recovery | regression cases for bad IDs, stray braces and missing closes; full 936-file Mutants Rising English text lint; `msg_compare.py` rerun; hash check | aligned bad-ID records now continue directly; delimiter recovery is marked provisional; translation comparison keeps parsed later entries; reports carry source context and say to rerun after fixing | closed |
| 2026-12-16 | `ce_matrix.py::handler_status` did not recognize `SCRIPT_ERROR_NOT_IMPLEMENTED`, marking `skill_contest` and `roll_dice` CE yes despite stub handlers on both engines | `api-index.tsv` and `check_ssl.py` could falsely approve calls that only report not-implemented and return 0 | regenerated index; generator checks pass; regression fixture fails on CE stub and sfall missing; full validator suite passes; repository scan found no calls in Mutants Rising or shipped references; CE and vanilla handler source independently reviewed | no current mod/reference call sites found; tool now rejects these calls | closed |
| 2026-12-16, graph page | `assets/dependency-graph/story.js` read `.map` with a 0xF0 byte header, it is 0xEC. No error was raised, script records came out shifted | wrong script-to-map links, wrong "in use" judgements, wrong location views | Found before release, nothing had been reported from it. Rerun compared with `_research/phase3/script-refs-merged.tsv` | 1194 of 1195 scripts agree. No findings changed | closed (no unit test yet) |
| 2026-12-16, graph page | `build-dependency-graph.js` and `app.js` listed no `.pro` files, so loose mod prototypes were never read; runtime assignment counted a script that only creates itself | scripts labelled unused while in use, or the reverse, and faults hidden with them | Fixed before the labels were pushed. Compared with `_research/phase3/script-refs-merged.tsv` | No script the table calls used is missed. The 11 unused scripts with missing ids match | closed (no unit test yet) |
| 2026-12-16 | `check_stripped_call_targets` reported an unquoted `call X;` inside dead code as "only a string names it"; `entry-procedure-misspelled` flagged helpers that code calls | false errors on 47 calls and 37 helper definitions in the Unofficial Patch and Restoration Project scan | full rescan of both projects, sfall examples and CE tests after the fix | all 47 call findings gone, the helper findings gone, remaining definitions read by hand. Nothing had been sent out | closed |
| 2026-12-16, graph page | Code review of the graph scanner and viewer. `worldmap.txt` and `create_spatial` not read as script use; `vault13.gam` lines with other comment forms skipped, shifting GVAR numbers; `//` in a string cut source lines; mods absent from `mods_order.txt` scanned; listed `gl*` and CE `hs_*` counted as in use; any engine probe downgraded all engine errors; source-only scripts not counted in the unused-variable caveat | scripts labelled unused while in use, or the reverse; hidden engine errors; wrong variable names | Mutants Rising CE scan before and after | 24 fewer scripts labelled unused (26 now "in a world map encounter"), node, edge and status counts unchanged. Other cases not present in this mod. No JS regression test yet; full browser check not run | open |
| 2026-12-16 | `validate_mod.py` compared `scan.local_var_max` with zero when it was `None`; `f2profile.py` treated an unset release path as the current working directory, and `run_target` could discard explicit layers | A mod-only scan could crash on an ordinary INT, and report spurious release/archive gaps based on the tool checkout instead of the game; missing base archives were not called out by name | regression tests; full rerun of the Mega-Mod `Data` scope; separate scan of `Map Edges\data`; compare old/new findings and inspect release-root files independently | Mega-Mod `Data`: only three bogus `resource-layer-unresolved` records disappeared (4,542 findings unchanged). `Map Edges\data`: completed 5 scripts, 0 parse failures; 8 runtime-dependent checks remain unchecked. Missing `master.dat`/`critter.dat` now produces explicit setup guidance when a release root is supplied. The corpus folder has no game executable/load-order file; the Steam comparison install contains both archives, confirming the prior current-directory probe was not a runtime chain. Original report retained; rerun report saved separately. | closed |

Files named `.names.json` in the research folder that are older than 2026-12-15 23:00 still hold the old names. Generate them again before use.

## Recheck of the Mutants Rising findings, 2026-12-15

Second method: plain text search in the decompiled scripts and a separate text file reader.

| Finding | Result |
|---|---|
| 57 missing texts in 28 scripts | all confirmed |
| `LVC47` and `LVI50` without a text file in the mod | confirmed |
| `CEDC13`, `CEDC53`, `CEDC53B` raise global variable 7 | confirmed |
| `init_hook` in `gl_ammopa` and `gl_weapon_reload` | confirmed, also by CE's own scan on 2026-12-16, which does not use `int2ssl` |
| local variable numbers in `ziradio`, `NCRC19`, `GROOMC69`, `khansc41`, `khansi1` | confirmed |
| 59 repeated text ids in 16 files, `GROOMC42.msg` and `CMBATAI2.msg` broken | confirmed |
| `LVC95`, special areas 45 and 46, other rows with level `source` | not part of this recheck. They come from reading source or a round trip |

Both methods use the output of `int2ssl`, so an error there would pass both. The round trip comparison covers that.
