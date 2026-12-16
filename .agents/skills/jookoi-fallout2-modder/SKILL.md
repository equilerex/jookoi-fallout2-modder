---
name: jookoi-fallout2-modder
description: Help users create, edit, troubleshoot, review, and statically validate Fallout 2 mods, including SSL scripts, dialogue, message files, engine configuration, and sfall/Community Edition compatibility. Use when a user describes a Fallout 2 modding goal or symptom, even if they do not know file names or scripting terms.
---

# Fallout 2 modding

Infer the modding goal from the user's words and inspect the relevant project files before asking for technical details.

## Route by task

`<skill dir>` is the absolute folder containing this file. Resolve skill paths from there. Run bundled commands from the mod workspace using the absolute script path, for example `python "<skill dir>/scripts/msg_lint.py" path/to/file.msg`.

Start with the row that answers the current question. For a broad reference, list its headings with `rg -n "^#{2,3} " "<skill dir>/references/FILENAME.md"` and read the matching range up to the next peer heading. Add another row only to answer a separate question.

| User goal or affected area | Read |
|---|---|
| Identify a script type, when a procedure runs, script linkage, global loading, or variables | [`references/script-model.md`](references/script-model.md) |
| Follow a common feature from request through connected files and checks | [`references/recipes.md`](references/recipes.md) |
| Write SSL, check types or operators, or use macros and array syntax | [SSL language](references/ssl-language.md) |
| Diagnose a compiler message, choose SSLC flags, or check optimizer stripping | [SSL compiler](references/ssl-compiler.md) |
| Add or debug dialogue, skill checks, barter, message lookup, `.msg` structure, or translations | [`references/dialogue-and-msg.md`](references/dialogue-and-msg.md) |
| Add an sfall feature, hook, global script, array, metarule, or compare sfall with CE behavior | [`references/sfall-on-ce.md`](references/sfall-on-ce.md) and, when target choice or portability matters, [`references/engine-choice.md`](references/engine-choice.md) |
| Choose sfall, Community Edition, or support both; detect an engine or assess portability | [`references/engine-choice.md`](references/engine-choice.md) |
| Edit `.pro`, `.lst`, `.map`, `.gam`, config, load order, or other game data | [`references/data-and-config.md`](references/data-and-config.md) |
| Set up a legal game copy, separate test folders, or a basic modding workspace | [`references/environment-setup.md`](references/environment-setup.md) |
| Configure or run a bundled tool, or scan a CE test install for missing APIs | [Tool setup and commands](references/setup-and-tools.md), the section for that check |
| Review source, decompiled scripts, or existing check findings | [`references/review-checklist.md`](references/review-checklist.md), plus the relevant domain references for the files involved |
| Work on Mutants Rising-specific names, script roles, or known engine requirements | Read the matching file: [`references/project-mutants-rising.md`](references/project-mutants-rising.md) for its layout and scripts; [`references/project-compat-audit.md`](references/project-compat-audit.md) for its engine dependencies. Do not generalize project-specific rules to other mods. |
| Audit compatibility across files | Start with the review checklist above. Trace findings across affected files and report unchecked areas. |
| Need the steps to wire a dialogue exchange or attach a script to an object | [Common tasks](references/recipes.md), only the matching workflow |
| User asks what this skill can do | Use [`assets/capability-overview.md`](assets/capability-overview.md), adapted briefly to the current installed tools. |

Read the [user-language map](references/user-language-map.md) only when the user's wording is unclear or unfamiliar, several causes or file areas are plausible, or you cannot confidently map the request to a reference. If the task and next step are clear, do not load the map. Then select the relevant row above.

## Look up a symbol

Read only the header and matching rows. For example, `rg -n "^(name|message_str)\t" "<skill dir>/assets/api-index.tsv"` returns the API header and records for one name.

| What you need | Exact match |
|---|---|
| Function or metarule | First column in `assets/api-index.tsv` |
| Macro and its defining header | First column in `assets/macro-index.tsv` |
| Hook number or name | First or second column in `assets/hooks.tsv` |
| Mutants Rising script ID or name | First or second column in `assets/project-mutants-rising-scripts.tsv` |

Use the target's support column. If a symbol is absent, report that it is “not in the index,” then investigate before relying on it. A support status alone cannot establish runtime behavior.

## Work through the change

1. Identify the outcome the user wants. Inspect the relevant mod files and nearby conventions before editing. Treat symptoms as clues; trace plausible causes across connected scripts, data, text, and configuration.
2. Determine the target engine from project evidence or user context. Ask only when the answer changes the implementation or compatibility result. For an unknown target, explain the assumption and prefer portable behavior when feasible.
3. Make the smallest complete change across the affected files. Preserve project conventions and user data. Use a work copy and a separate build folder. Show the diff before copying generated files into the mod, and copy them only after the user agrees. Never overwrite the original game installation or silently replace mod source or binaries.
4. Run the relevant check. For SSL use `scripts/check_ssl.py` with the target engine and, when relevant, `scripts.lst` and dialogue files. For messages use `scripts/msg_lint.py`, and for translations also use `scripts/msg_compare.py`. For bulk checks, read summary counts first and open individual findings with their source context as needed.
5. Account for warnings and `not-checked` items even on success. Static checks cover selected conditions. Test in the target engine when the change depends on runtime behavior. After a fix, rerun the affected check across the relevant scope and refresh any requested report.

## Safety and compatibility

- Work with Fallout 2 only. Do not apply Fallout 1 or FOnline guidance.
- Keep sfall and Community Edition as valid choices. Explain meaningful differences and side-by-side consequences without forcing a choice when both can meet the goal.
- Do not infer CE support from an sfall document alone. Use the checked-in source-backed references and index, and qualify partial or unverified behavior.
- Treat decompiled SSL as a reconstruction, not original source. Do not replace or recompile a mod from it without comparing against the original bytecode and testing the result.
- Use the user's project paths and local tool configuration. Do not hardcode machine-specific paths into shared files or reports.
- Keep project-specific guidance within its project references. Do not expose private repository locations in user-facing files or reports.

## Communication

Lead with the result. Keep it brief and easy to scan. Include only assumptions, caveats, and evidence that affect what the user should do.
