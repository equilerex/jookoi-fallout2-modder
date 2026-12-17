# Still to verify

Statements in the skill or in `little-known-facts.md` that rest on reading code. Remove a line when it has been run, and write the result into the note it came from. "CE" runs need only the engine and a test script. "sfall" needs the original engine with sfall, which the test tool cannot drive.

## CE, needs an object or a global script

- `start` runs twice at the first map load.
- Global scripts miss `map_enter_p_proc` of the first map after a load (new game done).
- A listed `gl*.int` is skipped.
- `scr_return` keeps its value between calls.
- A spatial script fires for every walking critter. Two tries inconclusive: the walking test critter may not have moved. Next: check its tile after the walk, and walk the player over the same spatial as a control.
- `HOOK_USEOBJON` arg2 is an object pointer. `use_obj_on_obj` does not fire the hook, needs a use through the interface.
- Party member `HOOK_BARTERPRICE` passes the offer in arg7.
- `HOOK_COMBATDAMAGE`: a dead-flagged target gets damage 1 when the hook returns zero. Read in `sfall_script_hooks.cc`. In game, ordinary hits reached the hook without the dead flag, so it needs an instant-death critical.
- Returning 0 from `HOOK_KEYPRESS` blocks the key. The test tool's keys skip the hook, it needs a command that sends a real key event.

## CE, needs changed data files

- LVARs of an object placed in a `saved=No` map file. A created object is gone on the next visit, so this needs a map edit.
- Config parsing and resource override order (`Data and config` notes).

## CE, unknown

- Length limits of the message window, floating text and dialog lines.
- Whether the engine at high game speed stalls on a script that errors every frame (seen once on a large mod).

## sfall or original engine

- Every "original engine" half of the notes: `message_str` below 1, no English fallback, `.msg` parser behavior on bad records and UTF-16, out of range variables giving 0, hook script order.
