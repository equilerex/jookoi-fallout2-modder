# Fallout 2 Community Edition

Checked at commit `2577e1cc` (2026-12-14) by reading the source. Nothing was tested in game.

## Findings

### 1. `init_hook` stops a script instead of returning a value

Level: `source`. `sfall_opcodes.cc:2722`, `interpreter.cc:2682`, `:2691`, `:2728`.

- The opcode (0x81ea) is left out on purpose as obsolete. An unknown opcode is a fatal script error, and the stopped script does not run again in that session.
- Mutants Rising 0.0.3 calls it in two global scripts (`gl_ammopa`, `gl_weapon_reload`). Both lose their effect. `--scan-unimplemented` reports both. The tracker for that mod (issue 699) has `init_hook` ticked.
- `SFALL_COMPATIBILITY.md` marks the group as supported and says in the notes that `init_hook` will not be implemented. It does not say that calling it stops the script.
- **Idea:** register it and always return 0. That is what sfall returns to any script registered with `register_hook`.

### 2. sfall switches that mods use and CE does not have

Level: `source`. Mutants Rising sets all four.

| sfall setting | What CE does instead | Effect in that mod |
|---|---|---|
| `DisableArroyoEvents` | always runs the Arroyo check (`scripts.cc`, `_scriptsCheckGameEvents`). The timers can be moved, the check of global variable 7 cannot be turned off | game over, see [mutants-rising.md](mutants-rising.md) |
| `DisableSpecialAreas` | always handles area 45 as the fake Vault 13 (`worldmap.cc`, `wmCheckGameAreaEvents`) | a real place can vanish from the world map |
| `ObjCanSeeObj_ShootThru_Fix` | not available, open in issue 699 | unknown |
| `AnimationsAtOnceLimit` | fixed at 64 (`animation.cc:48`) | unknown |

### 3. Reading a local variable outside the map's range gives -1

Level: `source`. `map.cc` `mapGetLocalVar`, `scripts.cc` `scriptGetLocalVar`. The original engine returns 0, and sfall does not change that. A script with a wrong number behaves differently on CE, for example `ziradio` in Mutants Rising.

### 4. Macros that stop the script

Level: `source`. `sfall_metarules.cc`, `intface_redraw` with an argument is a fatal error. The document says only the form without arguments works. The header macros `interface_redraw_all` and `interface_redraw_win` both pass an argument, so they stop the script too, and the document does not mention them.

### 5. Event procedures that never run

Level: `source`. `create_p_proc`, `combat_is_starting_p_proc` and `combat_is_over_p_proc` are in the name table of CE and of the original engine, but nothing calls them. Guides tell script authors to use `create_p_proc`. A debug message when a script defines one would help.

### 6. One byte written past the buffer for long INI names

Level: `source`. `sfall_ini.cc`, `parse_ini_triplet` and its callers. The length check allows a file name of 63 characters and a section name of 32, but the buffers are exactly 63 and 32 bytes, so the closing zero lands one byte behind them. Scripts reach this through `get_ini_setting`, `get_ini_string` and `set_ini_setting`. **Fix:** make both buffers one byte larger.

### 7. `HOOK_REMOVEINVENOBJ` arg3 differs for ten events, and sfall sends four numbers with no constant

Level: `source`. sfall passes the return address of the game's call to `item_remove_mult_` (0x477490). The 29 `RMOBJ_*` constants in sfall's `define_extra.h` are such addresses. CE's `RemoveInventoryObjectHookReason` enum (`sfall_script_hooks.h:303-331`) uses the same numbers. `fallout2.exe` has 35 such calls. For 25 of them both engines give the same number, including all three AI drug calls. For the other ten they differ:

| Event | sfall arg3 | CE arg3 |
|---|---|---|
| weapon put in a hand slot that already holds an item | `RMOBJ_REPLACE_WEAPON` (4658526) | `RMOBJ_EQUIP_WEAPON` |
| steal screen opens, target's left hand item | 4668174, no constant | `RMOBJ_LEFT_HAND_EQUIPED` |
| steal screen opens, target's right hand item | `RMOBJ_STEAL_VIEW` (4668206) | `RMOBJ_RIGHT_HAND_EQUIPED` |
| steal screen opens, target's armor | 4668238, no constant | `RMOBJ_ARMOR_EQUIPED` |
| ammo dropped on a weapon in the inventory | 4679069, no constant | hook does not run |
| party member changes level stage, armor taken off | 4808500, no constant | hook does not run |
| hidden items destroyed when a critter dies | `RMOBJ_ITEM_DESTROY_HIDDEN` | `RMOBJ_ITEM_DESTROYED` |
| everything dropped, caps | `RMOBJ_INVEN_DROP_ALL_CAPS` | `RMOBJ_ITEM_REMOVED_INVEN` |
| everything dropped, other items | `RMOBJ_INVEN_DROP_ALL_ITEM` | `RMOBJ_ITEM_REMOVED_INVEN` |
| item used up from the interface bar | `RMOBJ_USE_OBJ_INTERFACE` | `RMOBJ_USE_OBJ` |

CE never sends six of the sfall constants: `RMOBJ_REPLACE_WEAPON`, `RMOBJ_STEAL_VIEW`, `RMOBJ_ITEM_DESTROY_HIDDEN`, `RMOBJ_INVEN_DROP_ALL_CAPS`, `RMOBJ_INVEN_DROP_ALL_ITEM` and `RMOBJ_USE_OBJ_INTERFACE`. The first two exist in CE's enum (`StealView`, `ReplaceWeapon`) but nothing uses them. The other four are not in the enum. sfall's docs say `arg3` is an `RMOBJ_*` constant. That is incomplete, because the four numbers with no constant above have none.

Also, CE calls the hook with -2 when one item of a stack is wielded (`inventory.cc:4055`), where sfall skips the call. sfall calls the hook before the engine looks for the item, CE only once the item is found.

## Known and documented, listed so nobody reports it

- Hooks of several scripts run in the opposite order to sfall. Noted in the source and in `SFALL_COMPATIBILITY.md`.
- `set_fake_trait`, `fs_create`, `set_hero_style`, `set_hero_race` and `eax_available` do nothing.
- A script name over 13 characters in `scripts.lst` stops the list from loading. The original engine has the same limit.
