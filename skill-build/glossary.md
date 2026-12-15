# Glossary: one name per concept

For writers of the skill references. Use the term in column 1. Do not use the words in column 3 for that concept (quoting a user phrase or a source name is fine). Sources are short paths: `ce/` is `fallout2-ce/src/`, `ext/` is `_research/extract/sections/`, `api-index` is `assets/api-index.tsv`.

Prose says "the player". Code says `dude_obj`. Prose says "critter" for any creature object (NPC, monster, player). Say "NPC" only for a non-player critter that talks or acts in a script.

## Script kinds and attachment

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| script | A compiled `.int` program (source is `.ssl`) | program, module, file script | ext/ssl-script-source-format/019 |
| object script | Script attached to a critter, item, scenery or wall through its `.pro` or its map entry | NPC script, entity script | ext/ssl-script-source-format/019 |
| critter script | Object script on a critter. Holds `talk_p_proc`, `critter_p_proc` | NPC script, character script | ce/scripts.h:107 |
| item script | Object script on an item | | ce/scripts.h:106 |
| scenery script, wall script | Object script on scenery (doors, containers, ladders) or a wall. Engine type for these is [unverified] | door script (a door is scenery) | ext/ssl-script-source-format/019 |
| map script | One script per map, engine type "system". Cannot use LVARs, use MVARs | level script, area script | ce/scripts.cc:3256 |
| spatial script | Script that fires when the player steps on its tiles | trigger, trap script, zone | ce/scripts.h:104 |
| global script | `gl*.int` in `scripts\`, runs without an owning object. Needs `start` or a map procedure | background script, sfall script (too wide) | ce/sfall_global_scripts.cc:77 |
| hook procedure | A procedure passed to `register_hook_proc`. Runs when the engine reaches the hook. Chosen over "hook callback" because the API calls it `proc` | hook callback, hook handler, hook function | api-index |
| hook script | Old sfall file name style `hs_*.int`. CE has no loader for it [unverified, grep found none in `ce/`] | use for any hook procedure | sfall/artifacts/scripting/hooks.yml |
| script id | Line number of the script in `scripts.lst`. Stored in `.pro` and `.map` | script number, script index, SID (see SID) | ext/ssl-script-source-format/024 |
| SID | Id of a live script instance on an object. Different from script id | script id | ce/scripts.h |
| `scripts.lst` | The list that maps script ids to `.int` names and `# local_vars=N` | script list, scripts.txt | ce/scripts.cc:1774 |
| script name | Base name of the `.int`, 13 characters or fewer | script file name (when the number matters) | ce/scripts.cc:1774 |
| header | `.h` file included by a script (`define.h`, `command.h`, `sfall.h`) | include file, library | ext/ssl-script-source-format/007 |

## Procedures

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| procedure | A named block in a script (`procedure foo begin ... end`) | function (reserved for engine/API calls), method, subroutine | ext/ssl-script-source-format/014 |
| function | A built-in call from the API index (`obj_pid`, `set_sfall_global`) | command, builtin, opcode (see opcode) | api-index |
| event procedure | A procedure the engine calls by fixed name, such as `use_p_proc`. Source lists use "p_proc" for the suffix. Chosen over "p_proc" and "handler" because it says what it is | handler, callback, p_proc (alone), entry point | ext/ssl-script-source-format/015 |
| `start` | Initialisation procedure. Engine name exists in `gScriptProcNames` | main, init | ce/scripts.cc:173 |
| helper procedure | A procedure called only from the script itself | subroutine, utility | ext/ssl-script-source-format/014 |
| node | Helper procedure that is one step of a dialogue, conventionally `NodeNNN` | dialogue node procedure, state, branch | ext/ssl-script-source-format/023 |
| forward declaration | `procedure name;` line near the top. Needed before the first call | prototype (clashes with `.pro`), header | ext/youtube-transcripts/011 |
| `script_overrides` | Statement that tells the engine the script handled the event, skip the default | override flag, suppress | ext/ssl-script-source-format/017 |
| `fixed_param` | Value given to `timed_event_p_proc`, the third argument of `add_timer_event` | timer id, event id | ext/ssl-script-source-format/016 |
| `self_obj`, `source_obj`, `target_obj` | Context objects the engine sets for an event procedure | this, owner (for `self_obj`) | ext/ssl-script-source-format/016 |
| timer event | Delayed call scheduled with `add_timer_event`, delivered to `timed_event_p_proc`. Delay is in ticks, 10 per second | alarm, schedule, delayed event | ce/scripts.h:49 |
| tick | One game time unit, 1/10 second. `game_time` counts ticks | frame (frames belong to `set_global_script_repeat`) | ce/scripts.h:49 |

## Variables

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| script variable | `variable x;` in source. Lives in the script run, not saved as a game variable | local variable (clash with LVAR), temp variable | ext/ssl-script-source-format/013 |
| LVAR | Local variable of one script instance, read with `local_var(n)`. Count set in `scripts.lst`. Chosen over "local variable" in prose after the first use because decompiled code says `LVar0` | local var, instance variable, `LVar0` for the concept | ext/ssl-script-source-format/013 |
| MVAR | Map variable, `map_var(n)` and `set_map_var`. Saved with the map | map var, map global, per-map global | ext/ssl-script-source-format/013 |
| GVAR | Game global variable, `global_var(n)` and `set_global_var`. Index is the position in `vault13.gam`. Chosen over "global variable" alone to keep it apart from sfall global | global variable (alone), game var, quest variable | ext/ssl-script-source-format/013 |
| sfall global | `set_sfall_global`, `get_sfall_global_int`. String key must be exactly 8 characters (CE check). Works on both engines | sfall variable, custom global, ini global | ce/sfall_global_vars.cc:98 |
| exported variable | Variable shared between scripts with `export variable` and `import variable` | shared variable, extern | ext/another-scripting-tutorial/008 |
| `.gam` file | File that names and numbers the GVARs and MVARs (`vault13.gam`, per-map `.gam`) | globals file, variable list | ext/fallout-2-modding-guide/030 |
| constant | `#define NAME value`. Most `GVAR_`, `PID_`, `SCRIPT_` names are constants from headers | macro (when it takes no arguments), enum | ext/ssl-script-source-format/007 |
| macro | `#define name(args)` that expands to code. Many "functions" in mod code are macros, so check `macro-index.tsv` | helper function, inline | assets/macro-index.tsv |

## Dialogue and messages

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| dialogue | A conversation opened from `talk_p_proc`. Use "dialogue" in all spellings, never "dialog" in prose (the folder `text\...\dialog` and `.msg` names keep theirs) | dialog, conversation, chat, talk screen | ext/ssl-script-source-format/023 |
| reply | One NPC line in a dialogue (`gsay_reply`, `gsay_message`) | answer, NPC text, line (alone), response | ext/ssl-script-source-format/023 |
| option | One player choice in a dialogue (`giq_option`) | choice, answer, response | api-index |
| IQ gate | The first argument of `giq_option`. It shows the option by the player's Intelligence | IQ check, intelligence test | api-index |
| reaction | Mood value passed to `giq_option` and `gsay_message` (good, neutral, bad) | attitude, tone | api-index |
| talking head | The animated NPC face in the dialogue screen, chosen by `headNum` in `start_gdialog` | portrait, avatar | api-index |
| barter | The trade screen, opened with `gdialog_mod_barter` from a dialogue | trade window, shop screen, store | api-index |
| store box | Container that holds a trader's shop stock, swapped into the trader's inventory | shop chest, stock container | ext/fallout-2-modding-guide/031 |
| restock | Refilling a store box on a timer or map entry | refresh, replenish, respawn stock | ext/fallout-2-modding-guide/031 |
| message list | A numbered group of lines loaded from one `.msg` file, picked by the `NAME` constant | message file (for the numbered group), string table | ext/ssl-script-source-format/023 |
| message id | The number in `{id}{}{text}` inside a `.msg` | message number, msg index, line number | ext/ssl-script-source-format/023 |
| `.msg` file | Text file of `{id}{audio}{text}` entries. Dialogue lives in `text\<language>\dialog\` | text file, string file, translation file | ext/fallout-2-modding-guide/029 |
| float message | Text above a critter, `float_msg` | bark, speech bubble, floating text | api-index |
| display message | Line in the message log at the bottom, `display_msg` | log line, console, chat line | api-index |
| quest entry | A line in `quests.txt` with its text in `quests.msg`. Shown in the Pip-Boy by GVAR values | journal entry, task, objective | ext/fallout-2-modding-guide/030 |
| Pip-Boy | The in-game device. Quests and holodisks appear there | pipboy, PipBoy | ext/fallout-2-modding-guide/030 |

## File types and data

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| `.ssl` | Script source | script text, code file | ext/ssl-script-source-format/001 |
| `.int` | Compiled script the engine loads | binary, bytecode file, compiled script file | ext/ssl-script-source-format/001 |
| prototype | A `.pro` file. Defines the base stats and script id of one kind of object | proto (alone, in prose), template, blueprint | ext/fallout-2-modding-guide/025 |
| PID | Prototype id. `PID_` constants name them. A map object is an instance of a prototype | proto id, item id, object id | ext/fallout-2-modding-guide/025 |
| object | One placed instance on a map. Has a PID and may have its own SID | entity, instance (alone), prop | ce/scripts.h |
| `.map` | Map file with objects, spatial scripts, exit grids and the map script id | level file, area file | ext/fallout-2-modding-guide/022 |
| mapper | The BIS Mapper, the editor that edits `.map` and attaches scripts | map editor, level editor, GECK | ext/fallout-2-modding-guide/028 |
| exit grid | Map tile area that sends the player to another map or to the world map | map exit (alone), portal, teleporter | ext/fallout-2-modding-guide/022 |
| world map | The travel screen with locations and random encounters. Data in `worldmap.txt`, `city.txt`, `maps.txt` | overworld, travel map | ext/fallout2-docs |
| `.lst` file | Plain list file, the line number is the id (`scripts.lst`, `proto` lists) | index file, registry | ext/fallout2-docs__lst |
| `.cfg` / `.ini` | Settings text files. CE uses `fallout2.cfg` and `config\game.cfg`. sfall uses `ddraw.ini` and mod ini files | config file (alone), settings file | ce/content_config.cc:9 |
| `.dat` | Archive. Load order on CE is master_patches, critter_patches, mods, patchXXX.dat, ce.dat, f2_res_dat, critter.dat, master.dat | pack, zip, bundle | ce/game.cc:1435 |
| mod folder | The folder with the mod's loose files (`scripts`, `text`, `data`) that overrides the game archives | install folder (that is the game folder) | ce/game.cc:1435 |
| game folder | Folder with the game executable | install dir, root | ce/game_config.cc:130 |
| `ai.txt` | File of AI packets. A critter's `.pro` names its packet | AI file, behaviour file | ext/fallout2-docs__ai-txt |
| `party.txt` | File that sets which critters can join the party and their packets | companion file | ext/fallout2-docs__party-txt |

## Engines, hooks, API

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| engine | The program that runs the game: original executable, sfall on it, or CE | game, client, exe (alone), platform | plan, Engine rules |
| vanilla engine | The unmodified original `fallout2.exe` without sfall | base game, original (alone), stock | plan |
| sfall | The `ddraw.dll` extension for the original executable. Also the name of the extended script API | sFall, SFALL, sfall mod | sfall/ |
| CE | Fallout 2 Community Edition, a rebuilt executable that includes most sfall features. Write "Fallout 2 CE" once, then "CE" | F2CE, fallout2-ce (except the repo), community patch | ce/ |
| engine detection | Use `metarule_exist("set_rest_option")` (true on CE only). Version numbers cannot tell the engines apart, CE reports sfall 4.3.4 | check version, check `sfall_ver_*` | plan, ce/sfall_opcodes.cc |
| dual-engine | Works the same on CE and sfall. `dual: yes` in the index | cross-compatible, portable | api-index |
| engine-specific | Works on one engine only, always say which | special, exclusive | plan |
| API index | `assets/api-index.tsv`. The only list of functions, metarules and hooks the skill trusts | function list, docs, reference list | plan |
| ce status | The `ce` column: `yes`, `partial`, `stub`, `no` | support level, compatibility | api-index |
| stub | Function that exists on CE but does nothing useful, or prints an error | not implemented (that is `no`), empty function | api-index |
| unimplemented opcode | Not registered on CE. A call stops the script with "Undefined opcode" | missing function, unsupported call | ce/interpreter.cc:2728 |
| opcode | The numeric code behind a function in compiled `.int`. Use only when talking about bytecode or the `opcode` column | function (for the source call) | api-index |
| sfall function | Function added by sfall, kind `sfall opcode` or `metarule` in the index | extension function, new function | api-index |
| metarule | sfall function reached by name through `sfall_funcN("name", ...)` or a header macro. Probe with `metarule_exist`, `opcode_exists` | meta-function, sfall_func (alone) | api-index |
| hook | An engine point where sfall or CE calls your hook procedure. Named `HOOK_*`, numbered | event (events are the `*_p_proc` names), trigger, patch point | sfall/artifacts/scripting/hooks.yml |
| hook argument | Value read with `get_sfall_arg` or `get_sfall_arg_at` inside a hook procedure | hook param, hook input | api-index |
| hook return | Value set with `set_sfall_return`. Last one set wins. With several scripts on one hook CE runs the first registered first, sfall the last registered first | hook output, hook result | plan, api-index |
| global script type | Mode set by `set_global_script_type`: 0 local map loop, 1 player input, 2 world map, 3 both map loops | global script mode (use "type") | sfall docs global-scripts |

## Compile and decompile

| Term to use | Meaning | Do not use | Source |
|---|---|---|---|
| compiler | `sslc`, shipped as `compile.exe`. Writes `.int` from `.ssl` | builder, assembler, SSL compiler | ext/sfall-docs__sslc |
| preprocessor | The step that expands `#include` and `#define` (flag `-p`) | macro expander | ext/ssl-script-source-format/007 |
| decompile | Turn `.int` into `.ssl` with int2ssl. Output names are generic (`LVar0`, numbers instead of `PID_`) | disassemble, reverse, unpack | ext/how-to-decompile-a-script |
| recompile | Compile decompiled source again. Needs the original flags to give the same bytecode | rebuild | plan, Compile rules |
| short-circuit flag | Compiler flag `-s`. Without it both sides of `and`/`or` are evaluated. Decompiled code does not show which was used | lazy evaluation switch | plan, spike 1 |
| `andAlso`, `orElse` | Operators that always short-circuit, whatever flags are used | `&&`, `||` | plan, Compile rules |
| optimization level | `-O0`, `-O1` (default), `-O2`. Default strips procedures nobody names | optimise flag, strip flag | plan, spike 2 |
| stripped procedure | A procedure the compiler removed because no identifier names it. A procedure named only by a string is stripped | dead code, unused procedure | plan, spike 2 |
| flag class | Result of flag detection for a decompiled script: `-s`, no `-s`, either, needs manual diff | compile mode | plan, spike 1 |

## Choices where sources disagree

| Concept | Sources and their words | Pick and why |
|---|---|---|
| Script kinds | `scripts.h` knows 5 types: system, spatial, timed, item, critter. Guides list map, critter, item, scenery, wall, spatial, global, hook | Use the guide kinds. The engine types are not what a modder sees. Engine type for scenery and walls is [unverified] |
| Entry procedures | Guides say "p_proc procedures", doc 014 says "engine event procedure", sfall docs say "procedures" | "event procedure" |
| Hook code | `hooks.yml` says "hook script", doc 014 says "hook callback", API says `proc` | "hook procedure". "hook script" only for the old `hs_*.int` files |
| Variable kinds | Guide says "local variables", decompiler prints `LVar0`, `scripts.lst` says `local_vars` | LVAR, MVAR, GVAR as the names. Prose may spell them out once |
| Dialogue | Official folders and macros say "dialog", docs say "dialogue" | "dialogue" in prose, keep "dialog" in paths and names |
| Time unit | Docs and guides say "game ticks", sfall docs say "frames" for global script repeat | tick for game time, frame only for `set_global_script_repeat` |
| Engine names | "sfall 4.3.4" appears in CE's own version report | Never identify the engine by version number |
| Hooks on CE | `SFALL_COMPATIBILITY.md` marks `init_hook` supported, CE source does not register it | The API index (`ce: no`) wins |
