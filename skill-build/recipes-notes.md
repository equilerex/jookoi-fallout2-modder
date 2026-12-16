# Phase 7 recipe notes

## Scope

Three initial workflows for `references/recipes.md`: add or repair a dialogue exchange, attach an object script so the engine can call it, and add a Pip-Boy quest. These are cross-file user tasks where a recipe helps connect existing domain references without duplicating their detailed rules.

## Evidence used

- `references/dialogue-and-msg.md`, especially “Write and check a dialogue pair” and common failures.
- `references/script-model.md`, especially script types, event procedures, `.lst` linkage, and local variables.
- `references/data-and-config.md` for prototype script assignment and resource locations.
- `references/data-and-config.md` quest chain: script GVAR write, `vault13.gam`, `quests.txt`, `quests.msg`.
- Existing checked examples: `skill-build/samples/dialogue-and-msg/dialogue_node.ssl`, `scripts.lst`, and `skill-build/samples/script-model/zitem.ssl`.
- User direction: skill is the main coding partner. Bundled tools are used when they cover a concrete check; do not make a broad external toolkit prerequisite.

## Decisions

- Recipes are task flows: identify connected files, make the smallest coherent edit, use installed checks for relevant deterministic conditions, and explain what still needs an in-game check.
- Keep full syntax and engine facts in the domain references. Recipes link the steps conceptually but remain usable without reading a reference-to-reference chain.
- No skill tests or optimization run in this stage. Existing sample results are historical build evidence, not a new verification claim for this document.

## Still open

- Remaining recipes: quest/Pip-Boy state, variables, trader/restock, item effects, doors, map transitions, party join, and timers. Add in small batches from source-backed references.
- Decide which reusable starter files materially help users before adding `assets/templates/`; do not create empty or redundant templates.

## First draft status

- `references/recipes.md` currently covers dialogue, object-script attachment, and quest state linkage.
- The root router links the recipe page and keeps the user-language map conditional at the point of reference.
- No validator, compile, or optimization run was performed for this draft, per owner direction. The recipes contain workflows and no new code samples.
