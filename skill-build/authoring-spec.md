# Authoring spec for the skill references

Give this to every drafter. The reader is an LLM agent that helps a person mod Fallout 2. A clear request should start with the one reference or section that answers it. Add a read when it answers a distinct question.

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

- Start with one line of scope. Put the decision, command, or first check at the top of each section. Use compact tables, short rules, and only the detail needed to act.
- Order: model (how it works), mechanism tables, small patterns, traps (symptom, cause, fix), not possible with the nearest workaround. Drop what is empty.
- Use the terms in `skill-build/glossary.md`. The shipped files must not link to `skill-build/` or `_research/`.
- Keep references flat under `references/` and link to each one directly from `SKILL.md` with a clear read condition. Use heading ranges for independent questions within a topic, and split a file when its sections have distinct reasons to load. Resolve resource paths from the skill root. Use only in-package resources for runtime guidance.
- Name scripts as `scripts/<name>.py` and invoke them by absolute installed path from the user's workspace. State when to run them and how to interpret the result. For bulk runs, start with summary counts and read relevant findings from the report. Keep mechanical checks in tools and use the model for ambiguity and contextual review.
- Organize around user goals and affected artifacts, not a catalog of extracted source files. A task may cross script, message, prototype, map, and config domains. State dependencies and engine boundaries where the user must make a decision.
- Plain English, short sentences. No em dashes and no semicolons in prose. Backticks for names, paths and commands.
- Distill. No pasted paragraphs and no code from CE, sfall, RPU or UP.

## Who owns what

| File | Owns |
|---|---|
| `ssl-language` | syntax, types, operators, preprocessor, and array and string syntax |
| `ssl-compiler` | compiler diagnostics, flags, and optimizer behavior |
| `script-model` | script types, event procedures and when they run, context objects, variable kinds, `scripts.lst`, linking scripts to objects, global script loading |
| `dialogue-and-msg` | dialogue functions and flow, skill and IQ checks, barter calls, `.msg` format and lookup |
| `sfall-on-ce` | global script settings, hooks with arguments and returns, arrays, metarules, ini access, engine differences per area |
| `engine-choice` | choosing sfall, CE or both, detection, the list of what only one engine can do, portable alternatives |
| `data-and-config` | `.pro`, `.lst`, `.map`, `.gam`, text data files, cfg and ini keys, load order |
| `environment-setup` | one-time licensed game setup, required game files, engine install, modding-workspace layout, task-specific tools |
| `setup-and-tools` | bundled validators, compiler/decompiler configuration, commands, inputs, reports, limits |
| `review-checklist` | how to review source and decompiled code, bug patterns, what the tools cannot see |
| `recipes` | short cross-file workflows, with one selectable section per supported task |

## Skill information architecture

- `SKILL.md` stays a short, harness-portable entry point: trigger, task routing, required workflow, validation/approval boundary, and high-risk gotchas. It should not absorb reference catalogs.
- Keep references one level below the skill root. Each is directly loadable from `SKILL.md`, self-contained for its assigned domain, and scoped to one or two likely user tasks. No nested reference folders or reference-to-reference dependency chains.
- Load only the references needed for the task. For combined tasks, the router names each needed reference; shared facts have one clear owner.
- Keep reusable runtime assets in `assets/` and maintainer fixtures in `skill-build/`. Keep mechanical procedures in `scripts/`. Use exact name or ID lookups for generated tables and read only matching rows and their header.
- Preserve enough source, limits, and engine distinctions to support decisions and future static validation. Remove repetition and generic explanation, not evidence that changes what the agent should do.
- A domain validator should report deterministic facts with paths, line/record context, and severity. The AI review then classifies uncertainty, connects related findings, explains consequences, and requires a rerun after fixes. Never present heuristic recovery as a clean validation pass.
- Before handoff, reconcile `findings/` and durable `_research/` conclusions against [`skill-build/knowledge-coverage.md`](knowledge-coverage.md). Promote reusable modder guidance into its owning reference or validator. Keep project-specific defects in the project reference and findings records. Leave raw extracts and bulk outputs in research storage unless a minimal fixture is needed.

## User-intent routing

- Start from the user's goal, symptom, and vocabulary, then infer likely game concepts and affected artifacts. Do not require the user to know SSL terms or file extensions.
- Treat symptom language ("nothing happens", "wrong text", "stops after loading") as diagnostic evidence. Map it to plausible causes and checks, not a single assumed fix.
- In the runtime `SKILL.md`, place the conditional-load instruction directly beside the `references/user-language-map.md` link: load it only when wording or solution routing is unclear, unfamiliar, or has multiple plausible causes. Do not put that warning inside the map itself, where it is seen only after the unnecessary read. Expand the map as new recurring phrasings are encountered.
- Before editing, identify the requested outcome, affected files, target engine(s), and whether the user wants explanation, diagnosis, implementation, or review. Infer what is clear; ask only for missing details that change the implementation or compatibility result. State consequential assumptions.
- For multi-file changes, explain the dependency chain in user terms and validate the connected artifacts, not just the first file named.

## Capability-discovery response

- Include a reusable response template in `assets/` for prompts such as "What can this skill help me with?" or "What can you do for my mod?" The final root skill should direct the agent to use it for capability-discovery questions.
- Organize the answer around user goals: add or repair gameplay/dialogue/content, configure or choose an engine, diagnose a symptom, review compatibility, and validate a mod.
- Describe validation scripts as current bundled capabilities only after they exist and pass checks. Explain their practical scope: deterministic checks report file and source context; AI review triages likely false positives, relates findings, and explains impact; after fixes, run the checker again. Do not imply a comprehensive full-mod validation workflow is already available until the skill can perform and report it across the relevant domains.
- Name important boundaries plainly: static checks cannot prove runtime behavior; engine/version and project inputs affect conclusions; game testing may still be needed. Offer a concrete starting prompt or ask what the user wants to change.

## User-facing writing

- Use the tracked repository copies of [`jookoi-write-casual-technical`](../.agents/skills/jookoi-write-casual-technical/SKILL.md) and [`jookoi-md-design`](../.agents/skills/jookoi-md-design/SKILL.md) for user-facing text/templates and Markdown layout. Keep responses quick to read and scan: lead with the useful answer, use short sentences and small lists, and omit sales language, repeated caveats, and internal architecture details.
- Give enough context to act, but do not turn a simple capability question or status answer into a tutorial. Keep necessary uncertainty and validation limits in one clear sentence.
- The shipped Fallout 2 modding skill must not mention or depend on other skills. Distill these points into a short `SKILL.md` communication rule: answer first, use plain direct language, keep replies scannable and proportional to the task, state uncertainty plainly, and avoid padding, hype, and canned closers.

## Design provenance

- The initial repository planning used `jookoi-convert-docs-to-skill`, especially its user-language mapping, task-oriented design, source gathering, and verification workflow. Continue to preserve those strengths.
- Reconcile that workflow with `jookoi-create-skill` portability and progressive-disclosure rules: compact root router, flat references, explicit read conditions, and no reference-to-reference dependency chains. This authoring spec is the project-specific contract where the two skills differ in level of detail.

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
