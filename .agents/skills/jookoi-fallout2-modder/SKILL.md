---
name: jookoi-fallout2-modder
description: Help users create, edit, troubleshoot, review, and statically validate Fallout 2 mods, including SSL scripts, dialogue, message files, engine configuration, and sfall/Community Edition compatibility. Use when a user describes a Fallout 2 modding goal or symptom, even if they do not know file names or scripting terms.
---

# Fallout 2 modding

Help the user make or understand changes to a Fallout 2 mod. The user may describe gameplay or a symptom without knowing which file or system is involved. Infer the likely goal and investigate the relevant project files before asking them to translate it into technical terms.

## Route by task

Load only the reference files needed for the request. For work that crosses domains, load each relevant reference directly from this list.

| User goal or affected area | Read |
|---|---|
| Identify a script type, when a procedure runs, script linkage, global loading, or variables | [`references/script-model.md`](references/script-model.md) |
| Write or change SSL syntax, types, operators, compiler behavior, or a compile problem | [`references/ssl-language.md`](references/ssl-language.md) |
| Add or debug dialogue, skill checks, barter, message lookup, `.msg` structure, or translations | [`references/dialogue-and-msg.md`](references/dialogue-and-msg.md) |
| Add an sfall feature, hook, global script, array, metarule, or compare sfall with CE behavior | [`references/sfall-on-ce.md`](references/sfall-on-ce.md) and, when target choice or portability matters, [`references/engine-choice.md`](references/engine-choice.md) |
| Choose sfall, Community Edition, or support both; detect an engine or assess portability | [`references/engine-choice.md`](references/engine-choice.md) |
| Edit `.pro`, `.lst`, `.map`, `.gam`, config, load order, or other game data | [`references/data-and-config.md`](references/data-and-config.md) |
| Set up a legal game copy, separate test folders, or a basic modding workspace | [`references/environment-setup.md`](references/environment-setup.md) |
| Configure or run the bundled compiler, decompiler, or validators | [`references/setup-and-tools.md`](references/setup-and-tools.md) |
| Review source, decompiled scripts, or existing check findings | [`references/review-checklist.md`](references/review-checklist.md), plus the relevant domain references for the files involved |
| Work on Mutants Rising-specific names, script roles, or known engine requirements | Read the matching file: [`references/project-mutants-rising.md`](references/project-mutants-rising.md) for its layout and scripts; [`references/project-compat-audit.md`](references/project-compat-audit.md) for its engine dependencies. Do not generalize project-specific rules to other mods. |
| Audit a mod for engine compatibility or issues across files | Read the relevant domain references and run the checks available for those files. Current coverage is partial. Trace related findings across files, report paths and source context, and list the areas you could not check. Do not imply that a complete full-mod workflow is available yet. |
| User asks what this skill can do | Use [`assets/capability-overview.md`](assets/capability-overview.md), adapted briefly to the current installed tools. |

Load [`references/user-language-map.md`](references/user-language-map.md) only if the user's wording is unclear or unfamiliar, several causes or file areas are plausible, or you cannot confidently map the request to a reference. Do not load it when the goal and next step are already clear.

One-time game installation and modding-workspace setup is not documented yet. If asked, give only steps supported by the user's current project or authoritative sources, distinguish them from this skill's verified guidance, and do not imply that a complete setup guide is available.

## Work through the change

1. Identify the outcome the user wants. Inspect the relevant mod files and nearby conventions before editing. Treat symptoms as clues; trace plausible causes across connected scripts, data, text, and configuration.
2. Determine the target engine from project evidence or user context. Ask only when the answer changes the implementation or compatibility result. For an unknown target, explain the assumption and prefer portable behavior when feasible.
3. Read the relevant reference files and check function, metarule, hook, and macro names against `assets/api-index.tsv` or `assets/macro-index.tsv`. If a name is absent, say it is “not in the index” and investigate before relying on it. Do not guess its spelling or support. Index status is a compatibility signal, not proof of correct runtime behavior.
4. Make the smallest complete change across all affected files. Preserve project conventions and user data. Keep edited source in a work copy and generated output in a separate build folder. Show the diff before copying generated files into the mod, and copy them only after the user agrees. Never overwrite the original game installation or silently replace mod source or binaries.
5. Run the relevant bundled checks from `scripts/`. For SSL changes, use `check_ssl.py` with the intended engine and supply project context such as `scripts.lst` and dialogue files when relevant. For message work, run `msg_lint.py`; for translations, also run `msg_compare.py`. Use `decompile.py` only when inspecting compiled scripts. See `references/setup-and-tools.md` for arguments and result limits.
6. Read findings in context. A successful process exit can still include warnings or `not-checked` items. Static checks do not prove in-game behavior, general argument-type correctness, or full cross-file consistency. Explain what remains uncertain and test in the target engine when behavior depends on runtime or engine differences.
7. After fixing reported issues, rerun the affected check over the full relevant scope and refresh any requested Markdown report. Do not present an old report as validation of the fixed files.

## Safety and compatibility

- Work with Fallout 2 only. Do not apply Fallout 1 or FOnline guidance.
- Keep sfall and Community Edition as valid choices. Explain meaningful differences and side-by-side consequences without forcing a choice when both can meet the goal.
- Do not infer CE support from an sfall document alone. Use the checked-in source-backed references and index, and qualify partial or unverified behavior.
- Treat decompiled SSL as a reconstruction, not original source. Do not replace or recompile a mod from it without comparing against the original bytecode and testing the result.
- Use the user's project paths and local tool configuration. Do not hardcode machine-specific paths into shared files or reports.
- Keep project-specific guidance within its project references. Do not expose private repository locations in user-facing files or reports.

## Communication

Answer the user's question or state the result first. Use plain, direct language and short, scannable replies sized to the task. State assumptions and uncertainty plainly. Avoid padding, hype, and long explanations when a short one is enough.
