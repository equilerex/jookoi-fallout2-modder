# CE fork: mod scan

Static scan by `scan_fork_behaviour.py`. Nothing was played. Reasons: `docs/BEHAVIOUR_DECISIONS.md` in the fork.

| Target | Read | missing | partial | changed | lvar | neighbour | unread |
|---|---|---:|---:|---:|---:|---:|---:|
| Fallout 2 (Steam) | 1443 compiled scripts | 0 | 0 | 0 | 6 | 10 | 0 |
| Olympus (Steam folder) | 519 compiled scripts | 5 | 2 | 6 | 1 | 0 | 0 |
| MM 2.47.9.1 capture | 2305 compiled scripts | 6 | 0 | 0 | 8 | 45 | 0 |
| MM 2.47.9.1 corpus | 1802 compiled scripts | 6 | 0 | 0 | 7 | 45 | 0 |
| Sonora | 988 compiled scripts | 0 | 0 | 0 | 2 | 9 | 0 |
| Restoration Project | 1537 source files (no local variable checks) | 1 | 0 | 0 | 0 | 0 | 0 |
| Unofficial Patch | 1261 source files (no local variable checks) | 0 | 0 | 2 | 0 | 0 | 0 |

Counts are scripts. `changed` also lists `ddraw.ini` keys that name no script.

## Fallout 2 (Steam)

### Reads a local variable without having any (always -1)

Same as the original game. To fix a mod bug, set `local_vars` in `scripts.lst`.

| What | Scripts |
|---|---|
| no `local_vars` | bcbrahmn, ecwarpty, etgoo, milstfnd, ncnikki, nicasmac |

### Local variable index at or above own count

Mod bug on every engine: it reads or overwrites another script's variable. Raise `local_vars`.

| What | Scripts |
|---|---|
| index 1, count 1 | ncpitbos |
| index 10, count 10 | ahelder, ahhakun |
| index 11, count 10 | ahelder |
| index 11, count 11 | ccatech |
| index 16, count 16 | actemvil |
| index 3, count 3 | cstouch |
| index 5, count 5 | kclvatr |
| index 6, count 6 | nibasdor |
| index 7, count 7 | mcdthclw |
| index 9, count 9 | ocjimmy |

## Olympus (Steam folder)

### Needs something the fork does not have

Do not rely on this mod on the fork until it is built.

| What | Scripts |
|---|---|
| `hs_*.int` hook script file | hs_combatdamage, hs_deathanim2 |
| function `call_offset_r1` | gl_invenfilter |
| function `call_offset_v0` | gl_invenfilter |
| function `call_offset_v1` | gl_invenfilter |
| function `call_offset_v2` | gl_invenfilter |
| function `call_offset_v3` | gl_invenfilter |
| function `call_offset_v4` | gl_invenfilter |
| function `read_int` | gl_invenfilter, gl_sfall-mods |
| function `read_short` | gl_sfall-mods |
| function `write_byte` | gl_invenfilter |
| function `write_int` | gl_invenfilter |
| function `write_short` | gl_highlighting, gl_sfall-mods |

### Uses something that only partly works

Check the case in `assets/api-index.tsv` or `hooks.tsv`.

| What | Scripts |
|---|---|
| HOOK_REMOVEINVENOBJ (some reason values differ) | gl_invenfilter |
| function `read_byte` | gl_partycontrol |

### Behaves differently from upstream CE (same as sfall)

Nothing to change for a mod written for sfall.

| What | Scripts |
|---|---|
| HOOK_BARTERPRICE (arg7 is 0 for party trades) | gl_invenfilter |
| HOOK_KEYPRESS (returning 0 no longer blocks the key) | gl_highlighting, gl_invenfilter, gl_partycontrol, gl_sfall-mods |
| `register_hook_proc_spec` runs after normal hooks | gl_invenfilter |
| hook 19 has several scripts: last registered now runs first | gl_highlighting, gl_invenfilter, gl_partycontrol, gl_sfall-mods |
| hook 24 has several scripts: last registered now runs first | gl_highlighting, gl_invenfilter, gl_npcarmor, gl_partycontrol, gl_sfall-mods |
| hook 25 has several scripts: last registered now runs first | gl_npcarmor, gl_partycontrol |
| hook 27 has several scripts: last registered now runs first | gl_autodoors, gl_highlighting, gl_partycontrol |
| hook 31 has several scripts: last registered now runs first | gl_invenfilter, gl_partycontrol, gl_sfall-mods |

### Reads a local variable without having any (always -1)

Same as the original game. To fix a mod bug, set `local_vars` in `scripts.lst`.

| What | Scripts |
|---|---|
| no `local_vars` | sctrfrmt |

## MM 2.47.9.1 capture

### Needs something the fork does not have

Do not rely on this mod on the fork until it is built.

| What | Scripts |
|---|---|
| `hs_*.int` hook script file | hs_combatdamage, hs_deathanim2, hs_ondeath, hs_tohit, hs_useobjon |
| function `set_attacker_knockback` | hs_tohit |
| function `set_hero_style` | epai37 |
| function `set_target_knockback` | hs_tohit |

### Reads a local variable without having any (always -1)

Same as the original game. To fix a mod bug, set `local_vars` in `scripts.lst`.

| What | Scripts |
|---|---|
| no `local_vars` | bcbrahmn, bosgrd2, bosgrd3, frnklegs, lcmateos, milstfnd, sigcaobj, v23boss |

### Local variable index at or above own count

Mod bug on every engine: it reads or overwrites another script's variable. Raise `local_vars`.

| What | Scripts |
|---|---|
| index 1, count 1 | v14mardok |
| index 10, count 10 | bosinstr, fsempter, humphrey, rtribc12 |
| index 10, count 7 | dcsheila |
| index 100, count 10 | maria |
| index 101, count 10 | maria |
| index 11, count 10 | bosinstr, rtribc12 |
| index 11, count 11 | fcdrwong, fcfmatt, vcgrd2 |
| index 11, count 7 | dcsheila |
| index 11, count 8 | tribec7 |
| index 12, count 10 | rtribc12 |
| index 12, count 11 | vcgrd2 |
| index 12, count 12 | dcbilly, vcmainwk |
| index 12, count 7 | dcsheila |
| index 12, count 8 | tribec7 |
| index 13, count 10 | rtribc12 |
| index 13, count 12 | dcbilly |
| index 13, count 13 | mcdavin, rcfannie |
| index 13, count 7 | dcsheila |
| index 14, count 10 | rtribc12 |
| index 14, count 12 | dcbilly |
| index 14, count 13 | mcdavin |
| index 14, count 7 | dcsheila |
| index 15, count 10 | rtribc12 |
| index 15, count 12 | dcbilly |
| index 15, count 7 | dcsheila |
| index 16, count 12 | dcbilly |
| index 16, count 7 | dcsheila |
| index 17, count 12 | dcbilly |
| index 17, count 7 | dcsheila |
| index 18, count 12 | dcbilly |
| index 19, count 12 | dcbilly |
| index 2, count 1 | dlnter11, dlnter12 |
| index 2, count 2 | v14sldr6 |
| index 20, count 12 | dcbilly |
| index 20122, count 32 | eastereg |
| index 3, count 1 | postman |
| index 3, count 3 | v14sldr7 |
| index 4, count 1 | bcrobe, bnkrlvt2, bnkrlvt3, bnkrlvt4 |
| index 4, count 2 | r2rusty |
| index 4, count 3 | rayze |
| index 5, count 4 | demodog |
| index 5, count 5 | acmonk, acmonkk, acmonks, b21lbman, bcguard, kidndoor |
| index 6, count 3 | rayze |
| index 6, count 5 | acmonk, acmonkk, acmonks, b21lbman, bcguard, kidndoor, zcscorp |
| index 6, count 6 | acmonk2, nibasdor |
| index 7, count 7 | bosepgrd, dcsheila, tribec4, tribec5 |
| index 8, count 6 | acmonk2 |
| index 8, count 7 | dcsheila, tribec4 |
| index 8, count 8 | ncband |
| index 9, count 2 | ecslave |
| index 9, count 5 | kidndoor |
| index 9, count 7 | dcsheila, tribec4 |
| index 9, count 9 | hchench, nckitty, pard |

## MM 2.47.9.1 corpus

### Needs something the fork does not have

Do not rely on this mod on the fork until it is built.

| What | Scripts |
|---|---|
| `hs_*.int` hook script file | hs_combatdamage, hs_deathanim2, hs_ondeath, hs_tohit, hs_useobjon |
| function `set_attacker_knockback` | hs_tohit |
| function `set_hero_style` | epai37 |
| function `set_target_knockback` | hs_tohit |

### Reads a local variable without having any (always -1)

Same as the original game. To fix a mod bug, set `local_vars` in `scripts.lst`.

| What | Scripts |
|---|---|
| no `local_vars` | bosgrd2, bosgrd3, frnklegs, lcmateos, milstfnd, sigcaobj, v23boss |

### Local variable index at or above own count

Mod bug on every engine: it reads or overwrites another script's variable. Raise `local_vars`.

| What | Scripts |
|---|---|
| index 1, count 1 | v14mardok |
| index 10, count 10 | bosinstr, fsempter, humphrey, rtribc12 |
| index 10, count 7 | dcsheila |
| index 100, count 10 | maria |
| index 101, count 10 | maria |
| index 11, count 10 | bosinstr, rtribc12 |
| index 11, count 11 | fcdrwong, fcfmatt, vcgrd2 |
| index 11, count 7 | dcsheila |
| index 11, count 8 | tribec7 |
| index 12, count 10 | rtribc12 |
| index 12, count 11 | vcgrd2 |
| index 12, count 12 | dcbilly, vcmainwk |
| index 12, count 7 | dcsheila |
| index 12, count 8 | tribec7 |
| index 13, count 10 | rtribc12 |
| index 13, count 12 | dcbilly |
| index 13, count 13 | mcdavin, rcfannie |
| index 13, count 7 | dcsheila |
| index 14, count 10 | rtribc12 |
| index 14, count 12 | dcbilly |
| index 14, count 13 | mcdavin |
| index 14, count 7 | dcsheila |
| index 15, count 10 | rtribc12 |
| index 15, count 12 | dcbilly |
| index 15, count 7 | dcsheila |
| index 16, count 12 | dcbilly |
| index 16, count 7 | dcsheila |
| index 17, count 12 | dcbilly |
| index 17, count 7 | dcsheila |
| index 18, count 12 | dcbilly |
| index 19, count 12 | dcbilly |
| index 2, count 1 | dlnter11, dlnter12 |
| index 2, count 2 | v14sldr6 |
| index 20, count 12 | dcbilly |
| index 20122, count 32 | eastereg |
| index 3, count 1 | postman |
| index 3, count 3 | v14sldr7 |
| index 4, count 1 | bcrobe, bnkrlvt2, bnkrlvt3, bnkrlvt4 |
| index 4, count 2 | r2rusty |
| index 4, count 3 | rayze |
| index 5, count 4 | demodog |
| index 5, count 5 | acmonk, acmonkk, acmonks, b21lbman, bcguard, kidndoor |
| index 6, count 3 | rayze |
| index 6, count 5 | acmonk, acmonkk, acmonks, b21lbman, bcguard, kidndoor, zcscorp |
| index 6, count 6 | acmonk2, nibasdor |
| index 7, count 7 | bosepgrd, dcsheila, tribec4, tribec5 |
| index 8, count 6 | acmonk2 |
| index 8, count 7 | dcsheila, tribec4 |
| index 8, count 8 | ncband |
| index 9, count 2 | ecslave |
| index 9, count 5 | kidndoor |
| index 9, count 7 | dcsheila, tribec4 |
| index 9, count 9 | hchench, nckitty, pard |

## Sonora

### Reads a local variable without having any (always -1)

Same as the original game. To fix a mod bug, set `local_vars` in `scripts.lst`.

| What | Scripts |
|---|---|
| no `local_vars` | ycfinal, ysdorblc |

### Local variable index at or above own count

Mod bug on every engine: it reads or overwrites another script's variable. Raise `local_vars`.

| What | Scripts |
|---|---|
| index 2, count 2 | isfair |
| index 5, count 5 | ycmtnsld, ycpirtlk |
| index 7, count 7 | mcrdrbld, pcatmbrt, ycsantps, zccrvdlr, zcfarmer, zctraper |

## Restoration Project

### Needs something the fork does not have

Do not rely on this mod on the fork until it is built.

| What | Scripts |
|---|---|
| `set_hero_race` | epai37 |
| `set_hero_style` | epai37 |

## Unofficial Patch

### Behaves differently from upstream CE (same as sfall)

Nothing to change for a mod written for sfall.

| What | Scripts |
|---|---|
| hook 24 has several scripts: last registered now runs first | gl_k_8ball, gl_k_shelf |
