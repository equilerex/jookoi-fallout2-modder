# Little-known and misdescribed facts

What is still only read from code is listed in [`to-verify.md`](to-verify.md).

Raw notes for a later guide for Fallout 2 modders ("you probably didn't know this"). A fact belongs here when guides or official docs get it wrong, leave it out, or explain it badly, or when it surprises an experienced modder. Add new ones at the end of the fitting section. Short is fine, sorting comes later.

Each note: the fact, what is usually said (with the document), how we know. `tested` = compiled or run through a tool. `source` = read in engine or compiler code. Before saying that a document is wrong, open it and read the exact line. Nothing was tested in game unless it says so. CE = Fallout 2 Community Edition. Unless a note says otherwise, it holds for CE and the original engine.

## Language and compiler

- **A completed compiled-script sweep does not establish player reachability.** `validate_mod.py` resolves effective files when given `--release-dir`, but MAP/PRO attachment and dynamic script assignments need graph/data inspection. `audit_mod.py` joins those reports; placement is static evidence and missing placement remains unresolved. The graph builder's `--game-dir` reads base archives only, not the release's loose-file and mod-load-order chain. `source` (tool behavior and scanner limits; not gameplay tested)

- **`and` and `or` have the same priority and are read left to right.** `a or b and c` means `(a or b) and c`. Usual assumption: `and` binds tighter, as in other languages. Always write brackets. `tested`
- **`critical` does not protect a procedure from removal.** The sfall compiler document suggests it as the solution. Name the procedure in code, for example with `@name`. `tested`
- **`return` and `scr_return` are different.** `return` hands a value to the calling procedure, `scr_return` hands one to the engine. A language guide's grammar shows only `scr_return` as the return statement. `tested`
- **`not a == b` means `(not a) == b`.** Write `not (a == b)`. `tested`
- **There is no `&&`, `||` or `!`.** Ray's guide uses them. `tested`
- **A variable declared inside a loop is not reset on each pass** when its start value is a constant. It is set once when the procedure starts. `tested`
- **`floor -1.5` is -1, not -2.** It cuts toward zero. `source` Run in game on CE (2026-12-17): -1, and 1.5 gives 1.
- **The script editor's function list has errors.** Eight functions with a wrong number of arguments, 15 with a wrong return type, for example `obj_name` as returning nothing. `tested`
- **The compiler removes procedures that no code names.** A procedure whose name appears only in a string is removed too. `-O0` keeps them. `tested`
- **int2ssl can swap `and` and `or`.** `a and (b or 5) and d`, compiled with `-s`, comes back with the two swapped. Only seen with a plain number as the second value. `tested`
- **A decompiled script can lose its short-circuit evaluation.** The text looks the same, the recompiled script behaves differently unless `-s` is set again. `tested`

## When scripts run

- **`create_p_proc` never runs.** The script source format document says it runs when an object is created. The name is in the engine's table, but nothing calls it. The same goes for `combat_is_starting_p_proc` and `combat_is_over_p_proc`. `source` Run in game on CE (2026-12-17): not run for an object created in play. In a fight, `combat_is_starting_p_proc` and `combat_is_over_p_proc` did not run either.
- **A missing event procedure is not skipped.** CE runs `start` instead. The original engine runs the first procedure in the compiled file, which is `start` only if `start` is named first. `source` Run in game on CE (2026-12-17): a critter script without `critter_p_proc` ran `start` again and again (`script_action` 12), so code in `start` must check `script_action`. A missing `look_at_p_proc` ran `start` too (21).
- **`start` runs twice at the first map load:** once when the script is loaded and once as a map event. Guides say it is "supposed" to run once. `source`, from reading the load order
- **`critter_p_proc` has no fixed rate.** A tutorial says 10 times a second. The engine runs one critter script per pass of the main loop, in turn, so more critters means fewer runs each. `source` Run in game on CE (2026-12-17): in 5 seconds each scripted critter ran about 11 times with 1 added to a map, 10 with 4 and 5 with 34.
- **Timers also fire in combat.** Normal game time stands still there, but each combat round adds 5 seconds. `source` Run in game on CE (2026-12-17): a 3 second timer fired once per round, 50 ticks apart.
- **A spatial script fires for every walking critter,** not only for the player. `source`
- **`source_obj` is empty in `talk_p_proc`.** Use `dude_obj`. `source` Run in game on CE (2026-12-17): empty, `dude_obj` set.
- **`scr_return` keeps its value between calls.** Set it every time. The script editor's function list also leaves out its argument. `source`
- **Global scripts miss the `map_enter_p_proc` of the first map** after a new game or a load, because they are created after that map. `source` for CE Run in game on CE (2026-12-17): no `map_enter_p_proc` for the new game's first map, one for the next map. After a load not run.

## Numbers and variables

- **Scripts are counted from 1 in some places and from 0 in others.** The engine loads `scripts.lst` into an array that starts at 0, so line 1 is entry 0. From 1 (the line number): `SCRIPT_` constants, the map header field, message list numbers, script functions such as `create_object_sid` and `set_script`. From 0 (the array position): the script field in `.pro` files, and in the object and script records of a `.map`. One `.map` file holds both. Raw value to line: add 1. A wrong conversion gives no error, you get the neighboring script. `source`, checked on mod files
- **Scenery and wall scripts are item scripts for the engine.** `source`, checked on mod files
- **A wrong `local_vars` count is not harmless.** A modding guide says it works anyway. An index past the count can read and overwrite a variable of another script. `source` Run in game on CE (2026-12-17): with a count of 1, two scripts read and wrote each other's variable. With 2 they stayed apart.
- **A script with no `local_vars` has no variable at all.** `local_var` reads -1 and writes are dropped, so an `== 0` first-time check is never true and every bit flag reads as set. Same on the original game, upstream CE and sfall. `source`
- **Vanilla ships such scripts:** `milstfnd`, `ecwarpty`, `etgoo`, `ncnikki`, `nicasmac`, `bcbrahmn` (the last is unreachable code). Mutants Rising adds `fsbrodor`. Unofficial Patch and Restoration Project give `ecwarpty`, `etgoo`, `ncnikki` and `nicasmac` a `local_vars` count, which is the fix. An engine that returned 0 instead would repeat one-time events. `source` (`scripts.lst`, decompiled scripts, not played)
- **Past the end of the map's whole variable array** `local_var` reads 0 on the original game and sfall. Upstream CE reads -1. `source`
- **Objects a script created on a `saved=No` map are gone on the next visit**, and their local variables with them. A new one started at 0. `tested` in game on CE (2026-12-17). An object placed in the map file is not tested.
- **Variable numbers in `VAULT13.GAM` comments are wrong in the original game.** Two entries carry the number 101, and the comments for variables 102 to 129 are one too low. The engine counts by position. `tested` on the file
- **Reading a variable outside the range differs per engine.** Local variables outside the map's range and unknown map variables give -1 on CE, 0 on the original engine. `source` Run in game on CE (2026-12-17): both give -1. Original not run.
- **An sfall global with a text key needs exactly 8 characters.** With any other length nothing is stored and reading gives 0. `source` Run in game on CE (2026-12-17): an 8 character key returns the value, 5 and 9 characters read 0.
- **A name over 13 characters in `scripts.lst` stops the game from starting on CE.** The whole list fails to load, not only the later lines. 13 characters work, 14 end the game during start. `tested` in game on CE (2026-12-17). `source` `scripts.cc:1777`, `scripts.cc:1931`

## sfall and CE

- **Hook scripts run in opposite order.** sfall runs the last registered script first, CE the first registered. When several set a return value, a different script wins. `SFALL_COMPATIBILITY.md` mentions the order, but not this effect. `source` Run in game on CE (2026-12-17): two global scripts ran in registration order and the second one's return value won. sfall not run.
- **`HOOK_USEOBJON` arg2 is an object pointer.** CE's call site passes `objUsed`, although both the CE comment and sfall hook docs label it `int`. `source`, `fallout2-ce/src/sfall_script_hooks.cc:956` and `sfall/artifacts/scripting/hooks.yml:167`
- **`init_hook` stops the script on CE.** The compatibility document says it is not implemented, but not that calling it ends the script. Use `game_loaded`. `source` Run in game on CE (2026-12-17): a hook script stopped with `Undefined opcode 81ea`.
- **CE can list what a mod uses that CE lacks.** `fallout2-ce.exe --scan-unimplemented > scan.txt` in the game folder, then quit at the main menu. It also scans archives the game does not load, such as `sfall.dat`, so a hit there can be harmless. It does not show functions that work only partly. A check for unknown config keys is in the source, but nothing calls it. `tested` on Mutants Rising, the config part `source`
- **A listed `gl*.int` is not a global script.** CE skips every such file named in `scripts.lst`. The original sfall skips only names of up to 8 characters, so a longer name works there and fails on CE. `source`
- **CE reports itself as sfall 4.3.4.** A version check cannot tell the engines apart. `metarule_exist("set_rest_option")` is true on CE only. `source` Run in game on CE (2026-12-17): 4.3.4, and `metarule_exist("set_rest_option")` is 1.
- **`HOOK_COMBATDAMAGE` cannot leave a dead-flagged target at zero damage.** Both sfall and CE reset target damage to 1 when the hook returns zero or less while `DAM_DEAD` is set. The hook references omit this post-hook rule. `source`, `sfall/Modules/HookScripts/CombatHs.cpp` and `fallout2-ce/src/sfall_script_hooks.cc:1101-1104`
- **The `RMOBJ_*` numbers of `HOOK_REMOVEINVENOBJ` are code addresses.** They look random, but each one is the place in `fallout2.exe` that called the item remove function. Of the 35 such calls, 25 give the same number on both engines. The other 10 differ, and sfall sends four numbers that have no constant. sfall's docs mention neither fact. `tested` on the executable with `skill-build/tools/check_call_sites.py`, the CE part `source`
- **Returning 0 from `HOOK_KEYPRESS` blocks the key on CE only.** sfall ignores everything outside 1 to 263. `source`, CE `input.cc:1047-1060`, sfall `HookScripts/Common.cpp`, `KeyPressHook`
- **Party-member `HOOK_BARTERPRICE` differs in arg7.** sfall passes 0; CE passes the offer value. Both engines ignore hook returns for party-member trades. `source`, `sfall/Modules/HookScripts/MiscHs.cpp` and `fallout2-ce/src/inventory.cc:5497-5510`
- **`HOOK_ADJUSTRADS` only runs for the player.** The sfall call site checks `PID_Player`; CE returns early unless the object is `gDude`. `source`, `sfall/Modules/HookScripts/ObjectHs.cpp` and `fallout2-ce/src/critter.cc:397-406` Run in game on CE (2026-12-17): it ran for the player and not for another critter given radiation by script.
- **Another mod script can silently undo your damage hook.** With two other `HOOK_COMBATDAMAGE` scripts loading later, `set_sfall_return(0)` had no effect. Loading last, every hit did no damage. Global scripts load by name, so the name decides. `tested` in game on CE.

- **`get_viewport_x/y` and `set_viewport_x/y` are the world map scroll offset, not the local map view.** sfall reads and writes its engine variable `wmWorldOffsetX/Y`. Usual assumption: they scroll the town or dungeon view. Not in official CE; the fork implements them as sfall does. `source` (sfall `Handlers/Interface.cpp`), `tested` in game on the fork (set 40 and 30, read back 40 and 30).
- **`fs_create` returns 0 for the first file.** The id is an index into sfall's file list, so `if (fs_create(...))` is false for the first file. Check `>= 0`. Not in official CE; the fork matches sfall. `source` (sfall `FScreate`), `tested` in game on the fork.
- **`HOOK_CARTRAVEL` arg0 is the car speed in steps (3 to 8), arg1 is the final fuel use per tick.** Return 0 `-1` keeps the speed, return 1 sets the final fuel use with no clamp. Speed is 3, plus 1 for the blower, plus 1 for the upgrade, plus 3 for the supercar. Base fuel use is 100. Not in official CE. `source` (sfall `HookScripts/WorldmapHs.cpp`), `tested` in game on the fork (args 3 and 100 on a plain car).
- **`HOOK_ROLLCHECK` runs only for rolls that have an event id** (1 attack hit, 2 burst bullet, 3 skill, 4 repair, 5 doctor, 6 steal from the thief side, 7 steal from the target side). arg4 is `difficulty - d100`, so it is negative for a miss. Not in official CE. `source` (sfall), `tested` in game on the fork for event 1. Events 3 to 7 not run in game yet.
- **`roll_vs_skill` returns 0 without rolling when called from a global script or the setup script.** It needs a script id on the calling object. Do not use it to test skill rolls from a global script. `tested` in game on the fork. Official CE not checked.
- **`set_worldmap_heal_time` counts game minutes.** 0 is the vanilla real-time 1 second timer, -1 turns world map healing off. Usual assumption: it scales the vanilla timer. Not in official CE. `source` (sfall), `tested` in game on the fork (hp 8 to 28 with 1, 8 to 8 with -1).
- **`HOOK_ONEXPLOSION` runs once per checked tile, not once per explosion.** The return is the object found on that tile, 0 skips it. It cannot cancel a whole explosion. Not in official CE. `source` (sfall `ExplosionHs.cpp`), `tested` in game on the fork.
- **`HOOK_SUBCOMBATDAMAGE` has 12 args** (attack, target, rounds, DR, DT, bonus ranged damage, damage multiplier, difficulty percent, and more) and a returned value replaces the vanilla damage loop. Not in official CE. `source` (sfall), `tested` in game on the fork (12 args seen).
- **`HOOK_FINDTARGET` returns up to four targets.** `-1` for a slot keeps the engine's pick, 0 clears it. Not in official CE. `source` (sfall), `tested` in game on the fork.
- **`HOOK_BESTWEAPON` args are attacker, the engine's best, first choice, second choice, target.** Not in official CE. `source` (sfall), `tested` in game on the fork (needs an armed critter to fire).
- **Hooks run the last registered script first.** Registering the same procedure twice counts once. `register_hook_proc(hook, 0)` unregisters. `source` (sfall), `tested` in game on the fork. Official CE order not checked.
- **`add_trait` silently ignores a third trait and a repeat.** An out-of-range id returns -1 with an error line. Not in official CE. `tested` in game on the fork.
- **`set_xp_mod(200)` doubles every experience gain, `set_xp_mod(100)` is normal.** `tested` in game on the fork (+100 became +200).
- **`set_dude_obj` takes an object or 0.** 0 gives control back to the real player, and `real_dude_obj` returns the real player either way. Not in official CE. `source` (sfall), `tested` in game on the fork.
- **`get_last_attacker` is 0x8248 and `get_last_target` is 0x8249.** Easy to swap when porting. `source` (sfall opcode list), a swap was found and fixed in the fork this way.

- **The sfall compiler needs `-I<headers folder>` to find `sfall.h` and `define_lite.h`.** Without it the include is not found. Even with both headers, `TRAIT_TRAIT` and `PCSTAT_experience` are undefined in a global script; use the numbers 2 and 2. `tested` with the sfall 4.5.1 compiler.
- **Vanilla Fallout 2 ids used in tests.** Critters: Tough Thug 16777246, Raider 16777454, Deathclaw 16777224, Giant Ant 16777598. Items: Combat Knife 236, Sharpened Spear 280, .223 Pistol 241. Deathclaws carry no weapons, so a weapon-choice hook never fires for them. `source` (`.pro` files plus `pro_crit.msg` and `pro_item.msg` from `master.dat`), `tested` in game.
- **`critter_add_trait(critter, 1, 6, team)` sets a spawned critter's team** (trait type 1 object, param 6 team number). Without it a spawned critter does not fight the player. `tested` in game on the fork.
- **`attack_setup(attacker, target)` from a setup script starts a fight** in the next game tick. `tested` in game on the fork.

## Dialogue and message files

- **A `message_str` ID of 0 differs by engine.** CE accepts it at the opcode boundary, while the original engine returns `Error` for every ID below 1. Only `(0, 0)` and `(-1, -1)` are special empty-string pairs. `source`, CE `interpreter_extra.cc:3061-3087`, original `intextra.c:3941-3974`, `scripts.c:2621-2633` Run in game on CE (2026-12-17): ID 0 returns its text.
- **CE merges missing English IDs into an existing localized `.msg` file.** The original engine loads only the configured language path. A translation gap may therefore show English on CE and `Error` on the original engine. `source`, CE `message.cc:219-273`, original `message.c:161-235` Run in game on CE (2026-12-17): an ID missing from the localized file came from English, an ID in neither file gave `Error`.
- **Repeated `.msg` IDs replace earlier entries in both engines.** The parser does not preserve two separately addressable entries with the same ID. `source`, CE `message.cc:422-480`, original `message.c:335-375` Run in game on CE (2026-12-17): the later entry wins.
- **A 1024-byte field can write past the original engine's buffer.** Its parser checks length after writing; CE rejects a field at that boundary. Keep fields at 1023 bytes or fewer. `source`, CE `message.cc:511-562`, original `message.c:169-171, 433-470` Run in game on CE (2026-12-17): 1023 bytes loads, 1024 makes the whole file fail. The original's overflow is not run.
- **`skill_contest` and `roll_dice` compile as names but are stubs in both engines.** Their handlers report not implemented and return 0. `source`, CE `interpreter_extra.cc:620-631, 790-798`, original `intextra.c:701-723, 956-978` Run in game on CE (2026-12-17): both return 0 with plain numbers. `skill_contest` given critters, as its signature asks, stops the script with `integer expected`.
- **One bad record makes a `.msg` file fail once, then half work.** On CE the first `message_str` returns `Error`, later calls return the records before the bad one; everything from it on is lost. `tested` in game on CE (upstream `2577e1cc`), CE `scripts.cc` `scriptsGetMessageList`. Original engine not checked.
- **A UTF-16 `.msg` file loads nothing.** The parser reads bytes, so the first number field contains NULs and is rejected. `tested` in game on CE with a BOM. Original engine not checked.
- **A script string stops at 32766 bytes.** Longer concatenations are cut, and CE logs a warning on every push of the long string, which can stall the game for seconds in a loop. `tested` in game on CE.

## Data and config

- **The original and CE config parsers do not treat all INI-looking files the same.** Vanilla strips `;` comments, uses 256-byte lines, and recognizes `[` anywhere in a line. Current CE also strips `#`, uses a 2048-byte buffer, and requires `[` after leading whitespace. Keep shared config conventional: under 256 bytes per line, `;` comments only, and section headers at line start. `source`, `fallout2-re/src/game/config.c` and `fallout2-ce/src/config.cc`
- **Resource override order differs by runtime and version.** Vanilla's `xaddpath` prepends each later root, while current CE has an explicit ordered VFS chain and sfall's `LoadOrder` patch rearranges the classic chain. Do not assume a same-named loose file overrides the same archive in every engine. `source`, `fallout2-re/src/plib/xfile/xfile.c`, `fallout2-ce/src/game.cc`, `sfall/sfall/Modules/LoadOrder.cpp`
