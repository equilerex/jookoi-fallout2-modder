# Hook source audit

Status: complete for static source verification. All 33 table entries were checked against pinned sfall and CE implementation paths. Confirmed mismatches and omissions are corrected in the TSV and `api-details.json`.

**Confirmed findings:** party-member barter passes different arg7 values by engine; `HOOK_ADJUSTRADS` only runs for the player; both engines clamp dead-flagged `HOOK_COMBATDAMAGE` to at least 1. **Corrected 2026-12-16:** both earlier versions of the `HOOK_REMOVEINVENOBJ` arg3 claim were wrong. The first said sfall passes an address, CE a different reason enum, and nothing matches. The second said the same `RMOBJ_*` numbers apply on both engines and CE never sends four of them. The truth: the numbers match for 25 of 35 calls, ten differ, and CE never sends six constants. See its row. Two apparent issues (`HOOK_USESKILLON` object return type and `HOOK_STEAL` ret1 indexing) were false alarms after checking type conversion and inline-assembly offsets.

## Scope and method

- Start from the 33 rows in `.agents/skills/jookoi-fallout2-modder/assets/hooks.tsv`.
- Check sfall’s hook registration, argument setup, return handling, and call sites in `sfall/sfall/Modules/HookScripts*`.
- Check the CE hook call sites listed in each TSV row.
- Use `hooks.yml` as documentation to compare, not as implementation evidence.
- Record one status per hook: source-checked, mismatch, or unresolved. All 33 have been source-checked; none remain unresolved.

## Findings so far

| Hook | Status | Source evidence | Finding |
|---|---|---|---|
| `HOOK_USESKILLON` (35) | Source-checked | `sfall/sfall/Modules/HookScripts/Common.cpp`; `MiscHs.cpp`; `Modules/Scripting/ScriptValue.h` and `.cpp` | No mismatch. `ScriptValue(fo::GameObject*)` tags object pointers as `DataType::INT`, so `SetHSReturn` accepts a Critter pointer through the integer gate. `UseSkillOnHook_Script` then interprets the raw return as a pointer. The table’s `int or Critter` wording is consistent with this representation. |
| `HOOK_STEAL` (22) | Source-checked | `sfall/sfall/Modules/HookScripts/MiscHs.cpp`, `StealCheckHook`; `sfall/sfall/Modules/HookScripts/Common.cpp`, `SetHSReturn` | No mismatch. `rets[4]` is an inline-assembly byte offset of 4, so it reads the second `DWORD` (`ret1`), not array element 4. The documented XP override slot matches. |
| `HOOK_COMBATDAMAGE` (5) | Source-checked; documentation omission | sfall `CombatHs.cpp`, `ComputeDamageHook_Script`; CE `sfall_script_hooks.cc`, `scriptHooks_ComputeDamage` | Both engines reset target damage to 1 if the hook returns zero or less while `DAM_DEAD` is set. The sfall source comments call this a fix for zero-damage instadeath criticals. Neither behavior is stated in the hook return description. |
| `HOOK_REMOVEINVENOBJ` (9) | Mismatch / omission | sfall `InventoryHs.cpp`, `RemoveObjHook`, `BugFixes.cpp:630`; sfall `define_extra.h:144-173`; CE `sfall_script_hooks.h:303-331`, `item.cc:413-464`, `inventory.cc:4055`; `fallout2.exe` | sfall passes the return address of the call to `item_remove_mult_`. The `RMOBJ_*` constants are exactly those addresses: `tools/check_call_sites.py` finds a call to `0x477490` in front of all 29. `fallout2.exe` has 35 such calls. For 25 both engines give the same number. For ten they differ, see finding 7 in `findings/fallout2-ce.md`. sfall sends four numbers with no constant. CE never sends six of the sfall constants. CE also calls the hook with -2 for a wielded stack, and the moment of the call differs. |
| `HOOK_BARTERPRICE` (10) | Mismatch / omission | sfall `MiscHs.cpp`, `BarterPriceHook_Script`; CE `inventory.cc`, `barterComputeTablesWeight`; CE `sfall_script_hooks.cc`, `scriptHooks_BarterPrice` | For party-member trades, both engines ignore hook return values. However arg7 differs: sfall passes 0; CE passes the offer value. Arg2 is 0 for party-member trades in both engines. |
| `HOOK_ADJUSTRADS` (45) | Documentation imprecision | sfall `ObjectHs.cpp`, `AdjustRads_Script`; CE `critter.cc`, `critterAdjustRadiation` | Both engines limit the hook to `dude_obj`; “usually dude_obj” understates the restriction. |

## Source checks closed

| Hook | sfall implementation path | Result |
|---|---|---|
| `HOOK_TOHIT` (0) | `CombatHs.cpp`, `ToHitHook` | 8 arguments match the table. Return is clamped to `-99..999`. |
| `HOOK_CALCAPCOST` (2) | `CombatHs.cpp`, `CalcApCostHook_Script` and `CalcApCostHook2` | 5 arguments match. Non-weapon active-item path sets arg4 to 0; default AP cost is 2. |
| `HOOK_ITEMDAMAGE` (16) | `CombatHs.cpp`, `ItemDamageHook` | 6 arguments match. One return sets damage; two returns set min/max. |
| `HOOK_AMMOCOST` (17) | `CombatHs.cpp`, `AmmoCostHook_Script` | 4 arguments match. Negative return is ignored. The hook is skipped if the engine ammo-cost calculation returns `-1`. |
| `HOOK_COMBATTURN` (27) | `CombatHs.cpp`, `CombatTurnHook_Script`, `CombatTurnHook_End` | Start/end event values and load-resume flag match. Normal combat-end notification uses `-2`. |
| `HOOK_CANUSEWEAPON` (48) | `CombatHs.cpp`, `CanUseWeaponHook_Script` | Four arguments match. AI receives actual hit mode; UI checks use `-1`. Return is normalized to boolean. |
| `HOOK_DEATHANIM2` (4) | `DeathHs.cpp`, `CalcDeathAnim2Hook` | Argument slots and death animation override are passed through as described. |
| `HOOK_ONDEATH` (6) | `DeathHs.cpp`, `OnDeathHook` | One critter argument; no return consumed. |
| `HOOK_REMOVEINVENOBJ` (9) | `InventoryHs.cpp`, `RemoveObjHook` and item-consumption paths | Five argument slots match. Arg3 differs between engines for ten of the 35 calls, see the row above. Arg4 is the destination on the move path and 0 on other paths. |
| `HOOK_MOVECOST` (11) | `InventoryHs.cpp`, movement AP calculation hook | Critter, distance in hexes, and computed AP cost match the table. Return replaces the cost. |
| `HOOK_INVENTORYMOVE` (24) | `InventoryHs.cpp`, `InventoryMoveHook_Script` and hand-switch path | Three arguments match. Return `-1` preserves engine movement; other values can veto it. |
| `HOOK_INVENWIELD` (25) | `InventoryHs.cpp`, `InvenWieldHook_Script` and `InvenWieldHook_ScriptPart` | Five arguments match. Return `-1` preserves the engine handler. |
| `HOOK_ADJUSTFID` (26) | `InventoryHs.cpp`, `AdjustFidHook` | Vanilla FID and sfall-adjusted FID are passed in order; integer return replaces the FID. |
| `HOOK_BARTERPRICE` (10) | `MiscHs.cpp`, `BarterPriceHook_Script` | Ten arguments match in standard barter. Party trades use arg2=0 and ignore return values; arg7 differs from CE (sfall 0, CE offer value). |
| `HOOK_KEYPRESS` (19) | `Common.cpp`, `KeyPressHook` | Three arguments match. Return replaces DX key code only for values `1..263`. |
| `HOOK_MOUSECLICK` (20) | `Common.cpp`, `MouseClickHook` | Press/release and button number match. No return is read. |
| `HOOK_GAMEMODECHANGE` (31) | `Common.cpp`, `GameModeChangeHook` | Exit flag and previous game mode match. No return is read. |
| `HOOK_USEOBJON` (8) | `ObjectHs.cpp`, `UseObjOnHook_Script`, `UseObjOnHook`, `Drug_UseObjOnHook` | Three arguments match, including object pointer arg2. Drug-use path passes the player as both user and target. |
| `HOOK_USEOBJ` (18) | `ObjectHs.cpp`, `UseObjHook` | User and item object match. Return selects engine handling or overrides it. |
| `HOOK_USEANIMOBJ` (32) | `ObjectHs.cpp`, `UseAnimateObjHook_Script` | User, object, animation arguments match. Values above 64 are ignored in sfall; values at or below -1 skip animation. |
| `HOOK_DESCRIPTIONOBJ` (34) | `ObjectHs.cpp`, `DescriptionObjHook_Script` | Accepts string or integer return. CE accepts string only; sfall also accepts an integer pointer from the deprecated `get_string_pointer` path. |
| `HOOK_STDPROCEDURE` (40) | `ObjectHs.cpp`, `StdProcedureHook_Script`, `ScriptStdProcedureHook` | Six arguments and `-1` cancellation match. Start, critter, timed-event, and map-update handlers are excluded. |
| `HOOK_STDPROCEDURE_END` (41) | `ObjectHs.cpp`, `StdProcedureHook_Script`, `After_ScriptStdProcedureHook` | Same six argument slots after the procedure; no return is consumed. |
| `HOOK_ADJUSTRADS` (45) | `ObjectHs.cpp`, `AdjustRads_Script`, `critter_adjust_rads_hack` | Two arguments match; sfall checks `PID_Player`. CE's caller returns before invoking the hook unless object is `gDude`. |
| `HOOK_USESKILL` (21) | `MiscHs.cpp`, `UseSkillHook` | Four arguments match. `-1` keeps the engine handler; other values override. |
| `HOOK_WITHINPERCEPTION` (23) | `MiscHs.cpp`, `PerceptionRangeHook_Script`, `PerceptionRangeHook_Invoke` | Four arguments match, including the original result and call-type code. Return replaces the result. |
| `HOOK_RESTTIMER` (30) | `MiscHs.cpp`, `RestTimerHook_Script` | Four arguments and interrupt/continue return handling match. On ESC cancellation, arg0 repeats the last stored `gameTime` value. |
| `HOOK_EXPLOSIVETIMER` (33) | `MiscHs.cpp`, `ExplosiveTimerHook_Script` | Three arguments match. Return time must be nonnegative and is capped at 18,000 ticks; ret1 is applied only with valid ret0. |
| `HOOK_ENCOUNTER` (43) | `MiscHs.cpp`, `EncounterHook_Script` | Five arguments and map/cancel returns match. Scripted encounters and the Horrigan meeting do not trigger this hook. |
| `HOOK_AFTERHITROLL` (1) | `CombatHs.cpp`, `AfterHitRollHook_Script` | Five arguments and up to three returns match: hit result, bodypart, and target object. |

## Audit guardrails

- In MSVC inline assembly, `rets[4]` is a byte offset. Do not interpret it as C++ `rets[4]` element indexing.
- `ScriptValue(fo::GameObject*)` uses `DataType::INT`; an integer-only hook return gate still accepts object pointers.
- A documentation claim counts as source-checked only when the corresponding code path and its argument/return handling have been read.
- sfall's `allowNonIntReturn` gate defaults to false. The source enables it for `HOOK_DESCRIPTIONOBJ` and sfall-only `HOOK_BUILDSFXWEAPON`; the latter is outside this 33-row table.

## Version check

This audit examines the sfall and CE source checkouts currently present in the workspace. It does not use commit history as evidence or claim behavior beyond those checked-out source files. This is static source review, not an in-game test.

## Lesson

Compare the values for every call path, not only the names and not only the list of constants. The first claim matched addresses against the constant list and found nothing. The second compared constants and missed the ten call paths where the engines differ. Only a list of all 35 call paths settled it.
