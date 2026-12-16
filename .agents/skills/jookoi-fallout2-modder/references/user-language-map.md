# User language map

For a symptom, keep more than one plausible cause open until a check distinguishes them. For a requested outcome, trace the dependent artifacts instead of editing only the file the user happened to mention. Ask which engine (CE or sfall) when the answer changes engine-specific implementation; otherwise inspect the project or give the portable path. Check each function in `assets/api-index.tsv` column `ce`.

## Talking

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "when I talk to him nothing happens" | `talk_p_proc` missing or never reached, no script on the critter, script not in `scripts.lst` | critter script, `.pro` script id, `scripts.lst` | `references/script-model.md` |
| "clicking on him does nothing, no dialogue window" | script stops at run time. On CE an unimplemented opcode in a helper procedure does this | critter script, debug log | `references/review-checklist.md` |
| "he should say something else" | reply text changes, the id stays | `.msg` line with the reply id | `references/dialogue-and-msg.md` |
| "add a new question I can ask" | new option and a node | `giq_option` in a node, new `.msg` lines | `references/dialogue-and-msg.md` |
| "only smart characters get this option" | IQ gate | first argument of `giq_option` | `references/dialogue-and-msg.md` |
| "the text just says Error" | message id missing in the message list. `message_str` returns "Error" | `.msg` file of the script | `references/dialogue-and-msg.md` |
| "he says different things to men and women" | stat check on the player | node, `get_critter_stat` | `references/recipes.md` |
| "he should react to my karma or reputation" | read a GVAR | `global_var` in a node | `references/data-and-config.md` |
| "make him talk when I walk up" | start dialogue from proximity | `critter_p_proc` or spatial script, `dialogue_system_enter` | `references/recipes.md` |
| "a message above his head" | float message | `float_msg`, `.msg` line | `references/dialogue-and-msg.md` |
| "a line in the message log" | display message | `display_msg` | `references/dialogue-and-msg.md` |
| "he should give me an item for the quest" | create and add object | `create_object_sid`, `add_obj_to_inven` | `references/recipes.md` |

## Trading

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "I want him to sell things" | barter node plus a store box | `gdialog_mod_barter`, container `.pro`, critter script | `references/recipes.md` |
| "the shop should restock" | restock on a timer | store box script, `map_enter_p_proc`, `game_time` | `references/recipes.md` |
| "he should only sell these items" | store box content | container objects on the map | `references/recipes.md` |
| "prices are too high" | barter modifier or price hook | `gdialog_mod_barter(percent)`, `HOOK_BARTERPRICE` | `references/sfall-on-ce.md` |
| "bottle caps disappear from the dialogue after barter" | engine or sfall display bug in an old version | check engine version first | `references/review-checklist.md` |

## Fighting

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "I want the guard to attack if I steal" | critter script runs `pickup_p_proc` when the player is caught stealing | critter script, `attack_setup` | `references/recipes.md` |
| "change the chance to steal" | steal check hook, `HOOK_STEAL` (CE: yes) | global script | `references/sfall-on-ce.md` |
| "attack me when I enter the room" | spatial script or `critter_p_proc` | spatial script, `attack_setup` | `references/recipes.md` |
| "make him an enemy" | team number and AI packet | `.pro`, map object, `critter_add_trait` | `references/data-and-config.md` |
| "he runs away when hurt" | AI packet value | `ai.txt`, critter `.pro` | `references/data-and-config.md` |
| "something happens when he is shot" | `damage_p_proc` | critter script | `references/script-model.md` |
| "something when he dies" | `destroy_p_proc`, or `HOOK_ONDEATH` | critter script, global script | `references/script-model.md` |
| "change to-hit chance" | `HOOK_TOHIT` | global script | `references/sfall-on-ce.md` |

## Items

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "something happens when I use this item" | `use_p_proc` | item script, item `.pro` script id | `references/script-model.md` |
| "use the key on the door" | `use_obj_on_p_proc` of the door | scenery script | `references/script-model.md` |
| "effect when I equip it" | `HOOK_INVENWIELD` | global script | `references/sfall-on-ce.md` |
| "message when I pick it up" | `pickup_p_proc`. It also fires on stealing and looting | item script | `references/script-model.md` |
| "add or remove an item from the player" | inventory change | `add_obj_to_inven`, `rm_obj_from_inven` | `references/recipes.md` |
| "make a new weapon or armor" | new prototype plus name text | `.pro`, `pro_item.msg`, `.lst` | `references/data-and-config.md` |
| "describe the item differently" | `description_p_proc` with `script_overrides` | item script | `references/script-model.md` |
| "I put a script on the item but nothing runs" | item `.pro` has no script id | `.pro`, `scripts.lst` | `references/script-model.md` |

## Doors and containers

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "lock or unlock this door" | lock state | `obj_lock`, `obj_unlock` | `references/recipes.md` |
| "door needs a key" | `use_p_proc` with carrying check | scenery script | `references/recipes.md` |
| "container with random loot" | container filled on map entry | `map_enter_p_proc`, `add_mult_objs_to_inven` | `references/recipes.md` |
| "trap on a chest" | `use_p_proc` or `use_skill_on_p_proc` | scenery script | `references/recipes.md` |
| "lockpick should do something else" | `use_skill_on_p_proc` plus `script_overrides` | scenery script | `references/script-model.md` |

## Quests

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "add a quest to the Pip-Boy" | quest entry driven by a GVAR | `quests.txt`, `quests.msg`, `vault13.gam` | `references/data-and-config.md` |
| "quest should show as done" | GVAR reaches the done value in `quests.txt` | `set_global_var` in a node | `references/recipes.md` |
| "remember something for this NPC" | LVAR | `local_var`, `scripts.lst` | `references/script-model.md` |
| "remember something for this map" | MVAR | `map_var`, map `.gam` | `references/script-model.md` |
| "remember something for the whole game" | GVAR, or sfall global when no `.gam` edit is wanted | `global_var`, `set_sfall_global` | `references/script-model.md` |
| "giving XP or caps as a reward" | reward call in a node | `give_exp_points` | `references/recipes.md` |
| "a weird video plays when I set a variable" | GVAR index points at another entry | `vault13.gam` order, header | `references/data-and-config.md` |
| "variables are off after I added one" | `.gam` index is the line order | `vault13.gam`, `global.h` | `references/data-and-config.md` |

## Maps and travel

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "I want a new location on the world map" | world map entry plus map entry | `city.txt`, `maps.txt`, `worldmap.txt` | `references/data-and-config.md` |
| "this door leads to another map" | exit grid | mapper, `.map` | `references/data-and-config.md` |
| "start the game on my map" | start map setting | sfall `StartingMap` in `ddraw.ini`, CE `[start] map` in `config\game.cfg` | `references/data-and-config.md` |
| "something happens when I enter the map" | `map_enter_p_proc` | map script | `references/script-model.md` |
| "only the first time I come here" | `map_first_run` macro | map script | `references/recipes.md` |
| "when I step on this spot" | spatial script | mapper, `.map` | `references/script-model.md` |
| "random encounter should do X" | `HOOK_ENCOUNTER` (CE: yes) | global script | `references/sfall-on-ce.md` |
| "car fuel" | `car_gas_amount` reads the fuel, vanilla `metarule(METARULE_GIVE_CAR_GAS, amount)` changes it | any script | `references/sfall-on-ce.md` |
| "change how the car travels" | `HOOK_CARTRAVEL` (CE: no) | not available on CE | `references/engine-choice.md` |
| "map script stopped running" | map procedure is not called, check name and script id | map script, `scripts.lst` | `references/review-checklist.md` |

## Party members

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "he should join my party" | add to party | `party_add(self_obj)` in a node, `party.txt` | `references/recipes.md` |
| "join at game start" | call the join procedure from `map_enter_p_proc` | critter script | `references/recipes.md` |
| "remove him from the party" | `party_remove` | critter script | `references/recipes.md` |
| "companion forgets levels" | proto save state | `.pro`, sfall option | `references/data-and-config.md` |
| "control party member" | sfall option, not a script call | `ddraw.ini` [unverified on CE] | `references/engine-choice.md` |
| "intermittent: follow works then stops" | `critter_p_proc` heartbeat code | critter script | `references/review-checklist.md` |

## Time

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "do something after 10 seconds, 3 days" | timer event or `game_time` compare | `add_timer_event`, `timed_event_p_proc` | `references/recipes.md` |
| "only at night" | hour check | `game_time_hour` | `references/recipes.md` |
| "check every few seconds" | `critter_p_proc` or global script repeat | `set_global_script_repeat` | `references/sfall-on-ce.md` |
| "crash after resting 2+ hours" | rest hook script fault | `HOOK_RESTTIMER` handler | `references/review-checklist.md` |

## Interface

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "pop-up message box" | `message_box` metarule | global script | `references/sfall-on-ce.md` |
| "hide the interface" | `intface_hide` is sfall only (CE: no) | not available on CE | `references/engine-choice.md` |
| "a hotkey that does X" | `HOOK_KEYPRESS` | global script | `references/sfall-on-ce.md` |
| "the hotkey does nothing in this sfall" | version or setting | `ddraw.ini` | `references/data-and-config.md` |
| "add a perk" | fake perk or `Perks.ini` | `set_fake_perk`, `Perks.ini` | `references/sfall-on-ce.md` |
| "fake perk does nothing" | a fake perk only shows, it needs code | global script | `references/sfall-on-ce.md` |
| "buttons or windows on screen" | window functions, crash risk | `create_win` | `references/sfall-on-ce.md` |

## Mod does not work

| What the person says | Concept | Where it lives | Reference |
|---|---|---|---|
| "my script is in the mapper list but does nothing" | script not in the folder of `scripts.lst`, or the list line does not match the header | `scripts.lst`, `scripts.h` | `references/script-model.md` |
| "my last script overwrites the one before in the list" | known mapper list fault | `scripts.lst` | `references/setup-and-tools.md` |
| "works in sfall but not on CE" | engine difference | API index `ce` column | `references/sfall-on-ce.md` |
| "Undefined opcode" in the log | function not registered on CE | `ce: no` in the index | `references/engine-choice.md` |
| "I changed the file and nothing changed" | wrong folder or an archive wins | mod folder, `.dat` load order | `references/data-and-config.md` |
| "my ddraw.ini setting is ignored on CE" | CE copies some keys once into its own config | `fallout2.cfg`, `config\game.cfg` | `references/data-and-config.md` |
| "the script compiles but a procedure is missing" | stripped procedure, or one named by a string | compiler `-O` | `references/ssl-language.md` |
| "decompiled script behaves differently" | lost short-circuit flag | `-s`, flag class | `references/review-checklist.md` |
| "compiler says Expecting ;" | syntax, often a missing `;` or a call before the declaration | `.ssl` | `references/ssl-language.md` |
| "undefined symbol" | missing include, declaration or typo | `.ssl` headers | `references/ssl-language.md` |
| "Required constant" in a switch | case value must be a plain constant, not a `(91)` define [unverified] | `.ssl` | `references/ssl-language.md` |
| "game freezes at random with this mod" | updated sfall DLL, or a mod hook | engine version | `references/project-compat-audit.md` |
| "Mutants Rising crashes or a feature is missing" | mod depends on sfall or CE feature | mod audit | `references/project-compat-audit.md` |
| "which one should I use, CE or sfall" | engine choice | | `references/engine-choice.md` |
| "how do I set up the tools" | tools and paths | | `references/setup-and-tools.md` |

## Triage: symptom to first checks

| Symptom | Check in this order |
|---|---|
| Crashes when (action) | 1 Debug log with `[debug] mode=log` in `fallout2.cfg` on CE. 2 Which script ran last. 3 Function in the index with `ce: yes`. 4 Same save on the other engine. 5 `references/review-checklist.md` |
| "Error" text in dialogue | 1 Message id exists in the list. 2 `NAME` constant matches the `.msg` file. 3 `.msg` file saved in the right folder and encoding. |
| Nothing happens | 1 Script id on the object (`.pro` or `.map`). 2 Line in `scripts.lst` is at the id. 3 `.int` in `scripts\` of the mod folder. 4 Event procedure name spelled exactly. 5 `script_overrides` missing when the default still runs. |
| Works in sfall but not on CE | 1 Each function against the `ce` column. 2 `init_hook` and other `no` or `stub` rows. 3 Hook order with two scripts on one hook. 4 `ddraw.ini` key not migrated. |
| Dialogue ends or skips | 1 Node procedure declared before use. 2 `end_dialogue` or `gsay_end` placement. 3 Option targets exist. |
| Variable has wrong value | 1 Which kind (LVAR, MVAR, GVAR, sfall global). 2 `local_vars` count in `scripts.lst`. 3 `.gam` index. 4 sfall global key length is 8. |
| Compiles but behaves odd | 1 Compile flags. 2 Stripped procedures. 3 `and`/`or` with a null object on the left. |
| Item or door has no effect | 1 Script id on the prototype. 2 Event procedure matches the action. 3 `script_overrides`. |

## Pairs that people mix up

| Pair | The difference |
|---|---|
| script and `.int` | `.ssl` is the text you edit, `.int` is what the game loads. The game never reads `.ssl` |
| script and prototype | The `.pro` says which script id an object kind gets. The script does the logic |
| prototype and object | `.pro` is the kind of thing (PID). An object is one placed copy with its own state |
| script id and SID | Script id is the `scripts.lst` line. SID is a live instance |
| LVAR, MVAR, GVAR | Per script instance, per map, whole game. Map scripts have no LVARs |
| GVAR and sfall global | GVAR index in `vault13.gam`. sfall global is a name set from scripts |
| global script and map script | Global script runs everywhere with no object. Map script belongs to one map |
| event procedure and hook procedure | The engine calls the first by fixed name. The second must be registered |
| function and macro | Macro expands from a header. A macro may not exist without that header |
| CE and sfall | CE is a new executable with most sfall features. sfall extends the original one. Not the same API |
| `display_msg` and `float_msg` | Message log against text above a critter |
| vanilla and sfall function | Vanilla works anywhere. Check sfall functions per engine |
