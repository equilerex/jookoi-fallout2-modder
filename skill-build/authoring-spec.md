# Authoring spec for the skill references

Give this to every drafter. The reader is an LLM agent that helps a person mod Fallout 2. The person plays the game and does not know SSL. The agent loads one or two references per question and has the checking tools in `scripts/`.

After reading a file, the agent must be able to pick the right mechanism, write or change the script, text or data file, and know what differs between sfall and CE.

## Content

- Write what a strong general model gets wrong or cannot know: exact names, argument meaning, order of events, limits, engine differences, traps. Skip general programming.
- Teach latest CE and latest sfall only. Mutants Rising specifics belong in the two `project-*.md` files.
- Least power first: data or config, then a vanilla script, then an sfall function, then a hook.
- Fallout 2 only. Several sources mix in Fallout 1.

## Facts and sources

Trust order: tool run, then engine source (`fallout2-ce/src`, `sfall/sfall`, `fallout2-re` for vanilla), then `fallout2-docs` and the sfall docs, then guides, then tutorials. Transcripts and issues only show what people struggle with.

- Check every engine claim from a guide or tutorial in source before it goes in. Not confirmed: tag it `[unverified]` in place. Verified facts need no tag.
- Every function, metarule, hook and macro must be in `assets/api-index.tsv` or `assets/macro-index.tsv`. Engine procedures: `gScriptProcNames` in `fallout2-ce/src/scripts.cc`. Run `python skill-build/tools/check_names.py <file>`.
- Macros from a project's own headers (`define.h`, `command.h` of a mod) are not part of the API. Say so where a guide uses one.
- Engine status comes from the index. `SFALL_COMPATIBILITY.md` is wrong in places.

## Engine marks

- Works on both engines: no mark.
- Otherwise in place: `(sfall only)`, `(CE only)`, `(CE: partial, <what>)`, plus the portable alternative if there is one.

## Code samples

- Dual-engine unless the topic is engine-specific. Follow the plan's compile rules: `andAlso`/`orElse` when the right side depends on the left, procedures named by identifier, no `-s` assumption.
- Every sample passes `scripts/check_ssl.py --engine dual` with no error. Complete scripts where possible. Mark a fragment as a fragment, and test it inside a small script.
- A sample that needs a `.msg` file shows the lines and passes the message id check.
- Compiling does not prove that it works in game. Do not say "tested" for behaviour.
- Keep the samples as files in `skill-build/samples/<reference>/`, so a refresh can recheck them.

## Form

- 12K to 28K characters. Start with one line of scope. Tables and short rules. No history, no tutorials, no summary at the end.
- Order: model (how it works), mechanism tables, small patterns, traps (symptom, cause, fix), not possible with the nearest workaround. Drop what is empty.
- Use the terms in `skill-build/glossary.md`. The shipped files must not link to `skill-build/` or `_research/`.
- Link other references as `references/<name>.md`, scripts as `scripts/<name>.py`. Do not repeat what another reference owns, link to it.
- Plain English, short sentences. No em dashes and no semicolons in prose. Backticks for names, paths and commands.
- Distill. No pasted paragraphs and no code from CE, sfall, RPU or UP.

## Who owns what

| File | Owns |
|---|---|
| `ssl-language` | syntax, types, operators, preprocessor, compiler flags and what the optimizer removes |
| `script-model` | script types, event procedures and when they run, context objects, variable kinds, `scripts.lst`, linking scripts to objects, global script loading |
| `dialogue-and-msg` | dialogue functions and flow, skill and IQ checks, barter calls, `.msg` format and lookup |
| `sfall-on-ce` | global script settings, hooks with arguments and returns, arrays, metarules, ini access, engine differences per area |
| `engine-choice` | choosing sfall, CE or both, detection, the list of what only one engine can do, portable alternatives |
| `data-and-config` | `.pro`, `.lst`, `.map`, `.gam`, text data files, cfg and ini keys, load order |
| `setup-and-tools` | tools, install, build, commands, local paths |
| `review-checklist` | how to review source and decompiled code, bug patterns, what the tools cannot see |
| `recipes` | complete small features from request to files |

## Save facts as data

When you read function or hook docs anyway, add argument types, allowed values, and hook arguments and returns to `skill-build/api-details.json` with the source. Never guess. No separate pass.

## Known traps in the sources

- `and` and `or` have the same precedence in SSL and are read left to right: `a or b and c` means `(a or b) and c`. Shown by compiling. Always write brackets.
- The decompiler swaps `and` and `or` in `a and (b or 5) and d` when the code was compiled with `-s`.

- Script numbers: `scripts.lst`, headers, `.pro` and `.map` may count from 0 or from 1. Settle it from source once, in `script-model`, and link there.
- `scripts.lst` names over 13 characters: CE stops reading the list at that line (`scripts.cc`, `scriptsLoadScriptsList`).
- Old guides use the BIS compiler, `#define` macros without `-p`, and `hs_*.int` hook scripts. None of that is the current way.
- Hook order is reversed between sfall and CE when several scripts use the same hook.

## Save as you go

You can be cut off at any time. Keep the notes file named in your brief up to date: add each conclusion with its source when you reach it, and a short list of what is still open. Write the reference file section by section. Someone else must be able to continue from these two files alone.

## Report back

File and size, samples written and their check result, name check result, every `[unverified]` claim, facts where sources disagree, errors found in other files, what you left out on purpose.
