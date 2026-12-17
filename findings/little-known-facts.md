# Little-known and misdescribed facts

Raw notes for a later guide for Fallout 2 modders ("you probably didn't know this"). A fact belongs here when guides or official docs get it wrong, leave it out, or explain it badly, or when it surprises an experienced modder. Add new ones at the end of the fitting section. Short is fine, sorting comes later.

Each note: the fact, what is usually said (with the document), how we know. `tested` = compiled or run through a tool. `source` = read in engine or compiler code. Before saying that a document is wrong, open it and read the exact line. Nothing was tested in game unless it says so. CE = Fallout 2 Community Edition. Unless a note says otherwise, it holds for CE and the original engine.

## Language and compiler

- **`and` and `or` have the same priority and are read left to right.** `a or b and c` means `(a or b) and c`. Usual assumption: `and` binds tighter, as in other languages. Always write brackets. `tested`
- **`critical` does not protect a procedure from removal.** The sfall compiler document suggests it as the solution. Name the procedure in code, for example with `@name`. `tested`
- **`return` and `scr_return` are different.** `return` hands a value to the calling procedure, `scr_return` hands one to the engine. A language guide's grammar shows only `scr_return` as the return statement. `tested`
- **`not a == b` means `(not a) == b`.** Write `not (a == b)`. `tested`
- **There is no `&&`, `||` or `!`.** Ray's guide uses them. `tested`
- **A variable declared inside a loop is not reset on each pass** when its start value is a constant. It is set once when the procedure starts. `tested`
- **`floor -1.5` is -1, not -2.** It cuts toward zero. `source`
- **The script editor's function list has errors.** Eight functions with a wrong number of arguments, 15 with a wrong return type, for example `obj_name` as returning nothing. `tested`
- **The compiler removes procedures that no code names.** A procedure whose name appears only in a string is removed too. `-O0` keeps them. `tested`
- **int2ssl can swap `and` and `or`.** `a and (b or 5) and d`, compiled with `-s`, comes back with the two swapped. Only seen with a plain number as the second value. `tested`
- **A decompiled script can lose its short-circuit evaluation.** The text looks the same, the recompiled script behaves differently unless `-s` is set again. `tested`

## When scripts run

- **`create_p_proc` never runs.** The script source format document says it runs when an object is created. The name is in the engine's table, but nothing calls it. The same goes for `combat_is_starting_p_proc` and `combat_is_over_p_proc`. `source`
- **A missing event procedure is not skipped.** CE runs `start` instead. The original engine runs the first procedure in the compiled file, which is `start` only if `start` is named first. `source`
- **`start` runs twice at the first map load:** once when the script is loaded and once as a map event. Guides say it is "supposed" to run once. `source`, from reading the load order
- **`critter_p_proc` has no fixed rate.** A tutorial says 10 times a second. The engine runs one critter script per pass of the main loop, in turn, so more critters means fewer runs each. `source`
- **Timers also fire in combat.** Normal game time stands still there, but each combat round adds 5 seconds. `source`
- **A spatial script fires for every walking critter,** not only for the player. `source`
- **`source_obj` is empty in `talk_p_proc`.** Use `dude_obj`. `source`
- **`scr_return` keeps its value between calls.** Set it every time. The script editor's function list also leaves out its argument. `source`
- **Global scripts miss the `map_enter_p_proc` of the first map** after a new game or a load, because they are created after that map. `source` for CE

## Numbers and variables

- **Scripts are counted from 1 in some places and from 0 in others.** The engine loads `scripts.lst` into an array that starts at 0, so line 1 is entry 0. From 1 (the line number): `SCRIPT_` constants, the map header field, message list numbers, script functions such as `create_object_sid` and `set_script`. From 0 (the array position): the script field in `.pro` files, and in the object and script records of a `.map`. One `.map` file holds both. Raw value to line: add 1. A wrong conversion gives no error, you get the neighboring script. `source`, checked on mod files
- **Scenery and wall scripts are item scripts for the engine.** `source`, checked on mod files
- **A wrong `local_vars` count is not harmless.** A modding guide says it works anyway. An index past the count can read and overwrite a variable of another script. `source`
- **Variable numbers in `VAULT13.GAM` comments are wrong in the original game.** Two entries carry the number 101, and the comments for variables 102 to 129 are one too low. The engine counts by position. `tested` on the file
- **Reading a variable outside the range differs per engine.** Local variables outside the map's range and unknown map variables give -1 on CE, 0 on the original engine. `source`
- **An sfall global with a text key needs exactly 8 characters.** With any other length nothing is stored and reading gives 0. `source`
- **A name over 13 characters in `scripts.lst` stops the list there.** Every later script is missing. `source`

## sfall and CE

- **Hook scripts run in opposite order.** sfall runs the last registered script first, CE the first registered. When several set a return value, a different script wins. `SFALL_COMPATIBILITY.md` mentions the order, but not this effect. `source`
- **`HOOK_USEOBJON` arg2 is an object pointer.** CE's call site passes `objUsed`, although both the CE comment and sfall hook docs label it `int`. `source`, `fallout2-ce/src/sfall_script_hooks.cc:956` and `sfall/artifacts/scripting/hooks.yml:167`
- **`init_hook` stops the script on CE.** The compatibility document says it is not implemented, but not that calling it ends the script. Use `game_loaded`. `source`
- **CE can list what a mod uses that CE lacks.** `fallout2-ce.exe --scan-unimplemented > scan.txt` in the game folder, then quit at the main menu. It also scans archives the game does not load, such as `sfall.dat`, so a hit there can be harmless. It does not show functions that work only partly. A check for unknown config keys is in the source, but nothing calls it. `tested` on Mutants Rising, the config part `source`
- **A listed `gl*.int` is not a global script.** CE skips every such file named in `scripts.lst`. The original sfall skips only names of up to 8 characters, so a longer name works there and fails on CE. `source`
- **CE reports itself as sfall 4.3.4.** A version check cannot tell the engines apart. `metarule_exist("set_rest_option")` is true on CE only. `source`
- **`HOOK_COMBATDAMAGE` cannot leave a dead-flagged target at zero damage.** Both sfall and CE reset target damage to 1 when the hook returns zero or less while `DAM_DEAD` is set. The hook references omit this post-hook rule. `source`, `sfall/Modules/HookScripts/CombatHs.cpp` and `fallout2-ce/src/sfall_script_hooks.cc:1101-1104`
- **The `RMOBJ_*` numbers of `HOOK_REMOVEINVENOBJ` are code addresses.** They look random, but each one is the place in `fallout2.exe` that called the item remove function. Of the 35 such calls, 25 give the same number on both engines. The other 10 differ, and sfall sends four numbers that have no constant. sfall's docs mention neither fact. `tested` on the executable with `skill-build/tools/check_call_sites.py`, the CE part `source`
- **Returning 0 from `HOOK_KEYPRESS` blocks the key on CE only.** sfall ignores everything outside 1 to 263. `source`, CE `input.cc:1047-1060`, sfall `HookScripts/Common.cpp`, `KeyPressHook`
- **Party-member `HOOK_BARTERPRICE` differs in arg7.** sfall passes 0; CE passes the offer value. Both engines ignore hook returns for party-member trades. `source`, `sfall/Modules/HookScripts/MiscHs.cpp` and `fallout2-ce/src/inventory.cc:5497-5510`
- **`HOOK_ADJUSTRADS` only runs for the player.** The sfall call site checks `PID_Player`; CE returns early unless the object is `gDude`. `source`, `sfall/Modules/HookScripts/ObjectHs.cpp` and `fallout2-ce/src/critter.cc:397-406`

## Dialogue and message files

- **A `message_str` ID of 0 differs by engine.** CE accepts it at the opcode boundary, while the original engine returns `Error` for every ID below 1. Only `(0, 0)` and `(-1, -1)` are special empty-string pairs. `source`, CE `interpreter_extra.cc:3061-3087`, original `intextra.c:3941-3974`, `scripts.c:2621-2633`
- **CE merges missing English IDs into an existing localized `.msg` file.** The original engine loads only the configured language path. A translation gap may therefore show English on CE and `Error` on the original engine. `source`, CE `message.cc:219-273`, original `message.c:161-235`
- **Repeated `.msg` IDs replace earlier entries in both engines.** The parser does not preserve two separately addressable entries with the same ID. `source`, CE `message.cc:422-480`, original `message.c:335-375`
- **A 1024-byte field can write past the original engine's buffer.** Its parser checks length after writing; CE rejects a field at that boundary. Keep fields at 1023 bytes or fewer. `source`, finding in `findings/fallout2-re.md`
- **`skill_contest` and `roll_dice` compile as names but are stubs in both engines.** Their handlers report not implemented and return 0. `source`, CE `interpreter_extra.cc:620-631, 790-798`, original `intextra.c:701-723, 956-978`

## Data and config

- **The original and CE config parsers do not treat all INI-looking files the same.** Vanilla strips `;` comments, uses 256-byte lines, and recognizes `[` anywhere in a line. Current CE also strips `#`, uses a 2048-byte buffer, and requires `[` after leading whitespace. Keep shared config conventional: under 256 bytes per line, `;` comments only, and section headers at line start. `source`, `fallout2-re/src/game/config.c` and `fallout2-ce/src/config.cc`
- **Resource override order differs by runtime and version.** Vanilla's `xaddpath` prepends each later root, while current CE has an explicit ordered VFS chain and sfall's `LoadOrder` patch rearranges the classic chain. Do not assume a same-named loose file overrides the same archive in every engine. `source`, `fallout2-re/src/plib/xfile/xfile.c`, `fallout2-ce/src/game.cc`, `sfall/sfall/Modules/LoadOrder.cpp`
