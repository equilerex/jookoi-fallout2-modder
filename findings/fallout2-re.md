# Fallout 2 reverse-engineered source

## Source findings

- **A 1024-byte message field writes past its buffer.** The `.msg` loader allocates 1024-byte arrays for the number, audio and text fields (`src/game/message.c:169-171`). `message_load_field` stores the next byte and increments the length before rejecting only lengths greater than 1024; when the closing brace follows a 1024-byte payload, it writes the NUL terminator at `str[1024]` (`src/game/message.c:433-470`). CE rejects a field once the length reaches 1024, so 1023 bytes is the safe shared maximum (`fallout2-ce/src/message.cc:522-567`). This is source analysis only; it was not run in game. Modders should keep each `.msg` field below 1024 bytes. A code fix should reject before writing when there is no room for the byte and terminator.

- **`skill_contest` and `roll_dice` are registered but unimplemented.** The vanilla handlers call the not-implemented error path and return 0 (`src/int/support/intextra.c:701-723, 956-978`). CE does the same (`fallout2-ce/src/interpreter_extra.cc:620-631, 790-798`). The source also exposes their names and callers in the API lists, so successful compilation does not mean they work. Do not rely on either function. Source analysis only; not tested in game.
