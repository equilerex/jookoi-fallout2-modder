# Findings and research coverage

This file tracks which build findings and research outputs belong in the installed modding skill, a maintainer record, or neither. Do not copy the `_research` corpus wholesale. Keep useful evidence, but route modder-facing facts into the skill before handoff.

## Rule

For every checked finding or durable research conclusion, record one disposition:

| Disposition | Use when |
|---|---|
| **Skill** | The fact changes a modder's implementation, debugging, compatibility, or validation decision. Put it in the owning reference, data asset, or script report. |
| **Build record** | The fact explains an implementation choice, source audit, test result, or tool limit future maintainers need. Keep it in `skill-build/` or `findings/`. |
| **Project-specific** | The fact applies only to a named mod or third-party project. Keep it in the project reference and/or `findings/<project>.md`. Do not generalize it. |
| **Research only** | Raw excerpts, fetched issue bodies, bulk decompiles, temporary reproductions, and generated indexes used only during research. Keep them under `_research/` unless a future check needs a small fixture. |
| **Stale or superseded** | A newer source check invalidated it. Preserve only if the correction history matters, and mark the old claim clearly. |

Do not treat “not in the skill” as “lost.” Maintainer findings are separate from user-facing help. If a finding describes a repeatable user risk, also add the actionable rule to the skill and keep the original finding as evidence.

## `findings/little-known-facts.md` item map

Each bullet is mapped individually. “Integrated” means the current skill gives a modder-facing rule or lookup. It does not claim that every statement was re-tested in this pass.

| Finding | Destination | Disposition |
|---|---|---|
| SSL `and`/`or` precedence | `references/ssl-language.md` operators | Integrated |
| `critical` does not prevent procedure stripping | `references/ssl-compiler.md` optimizer table | Integrated |
| `return` vs `scr_return` | `references/ssl-language.md` statements | Integrated |
| `not a == b` precedence | `references/ssl-language.md` operators | Integrated |
| `&&`, `||`, `!` are not SSL | `references/ssl-language.md` operators; `references/ssl-compiler.md` traps | Integrated |
| Constant local initializer is set once | `references/ssl-language.md` variables | Integrated |
| `floor` truncates toward zero | `references/ssl-language.md` types and conversions | Integrated |
| Legacy function-list signature errors | `references/review-checklist.md` evidence order; `assets/api-index.tsv` | Integrated |
| Unreferenced procedures are stripped | `references/ssl-compiler.md` optimization | Integrated |
| int2ssl can swap `and`/`or` | `references/review-checklist.md` decompiler hazards | Integrated |
| Decompiled code may lose short-circuit behavior | `references/ssl-language.md` short-circuit operators; `references/review-checklist.md` | Integrated |
| `create_p_proc` and two combat event names are never called | `references/script-model.md` unreachable event names | Integrated |
| Missing event falls back to `start` | `references/script-model.md` missing procedure | Integrated |
| Object script `start` can run twice at initial map load | `references/script-model.md` order of events and traps | Integrated |
| `critter_p_proc` has no fixed frequency | `references/script-model.md` how often | Integrated |
| Timers progress in combat rounds | `references/script-model.md` timers | Integrated |
| Spatial script can fire for any walking critter | `references/script-model.md` spatial events and traps | Integrated |
| `source_obj` is empty in `talk_p_proc` | `references/script-model.md` event context and troubleshooting | Integrated |
| `scr_return` persists between calls | `references/script-model.md` return values and traps | Integrated |
| First map event is missed by newly created global scripts | `references/script-model.md` global scripts | Integrated |
| Script IDs count from 0 or 1 depending on storage | `references/script-model.md` numbering; `references/data-and-config.md` | Integrated |
| Scenery and wall scripts use item-script behavior | `references/script-model.md` script types | Integrated |
| `local_vars` overrun can overlap another script | `references/script-model.md` variables; `references/review-checklist.md` | Integrated |
| `VAULT13.GAM` comments misnumber variables | `references/data-and-config.md` GAM section | Integrated |
| Out-of-range variable reads differ by engine | `references/script-model.md` variable table | Integrated |
| sfall global string key must be eight characters | `references/script-model.md` and `references/sfall-on-ce.md` | Integrated |
| Overlong `scripts.lst` name stops loading | `references/script-model.md` scripts list limits | Integrated |
| Hook order differs between engines | `references/sfall-on-ce.md`; `assets/hooks.tsv`; `references/review-checklist.md` | Integrated |
| `HOOK_USEOBJON` arg2 is an object pointer | `assets/hooks.tsv`; `references/sfall-on-ce.md` | Integrated |
| CE `init_hook` call can stop a script | `references/sfall-on-ce.md`; `references/review-checklist.md` | Integrated |
| CE `--scan-unimplemented` scope and false positives; uncalled config-key scan | `references/setup-and-tools.md`; `references/review-checklist.md`; maintainers retain the uncalled config-key checker as a future validation lead | User-facing scan limits integrated; config-key detail retained for later validator design |
| A listed `gl*.int` is not loaded as a global | `references/script-model.md` global scripts | Integrated |
| CE version string cannot identify the engine | `references/engine-choice.md`; `references/sfall-on-ce.md` | Integrated |
| `HOOK_COMBATDAMAGE` dead-flag damage floor | `assets/hooks.tsv`; `skill-build/hook-source-audit.md` | Integrated in machine-readable hook entry and maintainer audit |
| `HOOK_REMOVEINVENOBJ` call-site value differences | `assets/hooks.tsv`; `references/sfall-on-ce.md`; `findings/fallout2-ce.md` | Integrated; 35 call paths reconciled in commit `5ab9a64` |
| `HOOK_KEYPRESS` zero return differs | `assets/hooks.tsv`; `references/sfall-on-ce.md` | Integrated |
| Party barter arg7 and ignored returns | `assets/hooks.tsv`; `references/sfall-on-ce.md` | Integrated |
| `HOOK_ADJUSTRADS` only runs for player | `assets/hooks.tsv`; `references/sfall-on-ce.md` | Integrated |
| `message_str` ID 0 engine difference | `references/dialogue-and-msg.md` message IDs | Integrated |
| CE localized-message English fallback differs | `references/dialogue-and-msg.md` lookup and translation checks | Integrated |
| Duplicate `.msg` IDs replace earlier entries | `references/dialogue-and-msg.md` parser behavior | Integrated |
| Shared `.msg` field safe limit is 1023 bytes | `references/dialogue-and-msg.md`; `scripts/msg_lint.py` | Integrated |
| `skill_contest` and `roll_dice` are stubs | `references/dialogue-and-msg.md`; `assets/api-index.tsv` | Integrated |
| INI parser differences and safe shared syntax | `references/data-and-config.md` shared INI syntax | Integrated |
| Resource override order varies | `references/data-and-config.md` load order | Integrated |

## Other findings

### Engine and tool findings

| Finding | Destination | Disposition |
|---|---|---|
| CE `init_hook` fatal behavior | `references/sfall-on-ce.md`; `references/project-compat-audit.md` | General rule integrated; MR impact stays project-specific. |
| CE-specific sfall config switches | `references/project-compat-audit.md` | Project-specific effects retained; do not generalize to other mods. |
| Out-of-range local variable reads differ | `references/script-model.md`; `references/project-compat-audit.md` | General engine difference integrated; MR examples retained in the project audit. |
| CE fatal `intface_redraw` macro expansions | `references/sfall-on-ce.md`; `assets/api-index.tsv` | General rule integrated. |
| Uncalled event procedures | `references/script-model.md` | General rule integrated. |
| CE INI buffer boundary for long names | `references/sfall-on-ce.md`; `findings/fallout2-ce.md` | User-facing limit integrated; implementation defect retained as engine finding. |
| `HOOK_REMOVEINVENOBJ` ten differing values | `assets/hooks.tsv`; `references/sfall-on-ce.md`; `findings/fallout2-ce.md` | Integrated and source-audited across all 35 call paths. |
| `.msg` buffer overrun at the 1024-byte boundary | `references/dialogue-and-msg.md`; `scripts/msg_lint.py`; `findings/fallout2-re.md` | Safe shared limit and checker integrated; engine defect retained as source finding. |
| `skill_contest` and `roll_dice` stubs | `references/dialogue-and-msg.md`; `assets/api-index.tsv`; `findings/fallout2-re.md` | Unsupported status integrated. |
| int2ssl boolean-operator swap | `references/review-checklist.md`; `findings/int2ssl.md` | Reproduced pattern and recovery warning integrated. |
| int2ssl hides short-circuit semantics | `references/ssl-language.md`; `references/review-checklist.md`; `findings/int2ssl.md` | Recompile guidance integrated. |
| Six MR scripts fail to decompile | `references/setup-and-tools.md`; `findings/int2ssl.md` | Tool limitation and filenames retained; no engine claim. |

### Project-specific findings

| Source | Destination | Disposition |
|---|---|---|
| Mutants Rising: caught-stealing game-over behavior | `references/project-compat-audit.md` row 1; `findings/mutants-rising.md` | Project-specific consequence and evidence retained. |
| Mutants Rising: two global scripts fail on CE | `references/project-compat-audit.md` row 2; `findings/mutants-rising.md` | Project-specific consequence; generic `init_hook` rule is in `sfall-on-ce.md`. |
| Mutants Rising: Norman Vault/NCR Farm world-map behavior | `references/project-compat-audit.md` row 3; `findings/mutants-rising.md` | Project-specific consequence retained. |
| Missing `.msg` files for `LVC47` and `LVI50` | `findings/mutants-rising.md`, smaller findings table | Project-specific missing resources retained. |
| `ziradio` reads local variables at 1327 and 961 | `findings/mutants-rising.md`; general bounds rule in `references/script-model.md` | Project-specific likely GVAR correction retained; requires confirmation before changing. |
| `NCRC19` writes local variable 628 | `findings/mutants-rising.md`; general bounds rule in `references/script-model.md` | Project-specific likely GVAR correction retained; requires confirmation before changing. |
| `GROOMC69`, `khansc41`, `khansi1` exceed declared local-variable counts | `findings/mutants-rising.md`; general bounds rule in `references/script-model.md` | Exact project counts and suggested increases retained. |
| `LVC95` bare-number `or` expressions | `findings/mutants-rising.md`; general SSL precedence/boolean guidance in `references/ssl-language.md` | Project-specific affected scripts and proposed condition retained. |
| Malformed but unused `GROOMC42.msg` entry | `findings/mutants-rising.md`, smaller findings table | Project-specific; file has no current callers. |
| Malformed but unused `CMBATAI2.msg` entry | `findings/mutants-rising.md`, smaller findings table | Project-specific; CE loads a different file. |
| 59 duplicate IDs across 16 MR message files | `findings/mutants-rising.md`; general detection in `scripts/msg_lint.py` | Per-file counts retained in the finding; rerun the current lint before changing. |
| `GVAR_TOWN_REP_NCR15` names both 60 and 628 | `findings/mutants-rising.md`; relevant project map in `references/project-mutants-rising.md` | Project-specific duplicate name and actual usage retained. |
| 57 missing message IDs in map-placed scripts | `findings/mutants-rising.md`, “Texts that show Error” table; general check in `scripts/msg_lint.py` and `scripts/check_ssl.py` | Exact script, map, file, and IDs retained in the project finding. |
| sfall `AnimationsAtOnceLimit=127` vs CE fixed 64 | `findings/mutants-rising.md`; `references/project-compat-audit.md` | Project-specific impact; no portable workaround recorded. |
| sfall `ObjCanSeeObj_ShootThru_Fix` has no CE counterpart | `findings/mutants-rising.md`; `references/project-compat-audit.md` | Project-specific usage and uncertain gameplay impact retained. |
| MR `f2_res.ini` values are not read on CE | `findings/mutants-rising.md`; config ownership in `references/data-and-config.md` | Project-specific conflicting values retained. |
| `[CombatControl]` setting is in ignored `sfall.dat` content | `findings/mutants-rising.md`; CE archive scope in `references/setup-and-tools.md` | Project-specific unused configuration retained. |
| MR world-map encounter settings have no confirmed CE equivalent | `findings/mutants-rising.md` | Unresolved; remains explicitly unverified. |
| 118 listed scripts have no scanned map/prototype use; 15 source scripts are unlisted | `findings/mutants-rising.md`, “Leftovers” | Project-specific inventory retained; verify actual runtime generation/use before deleting anything. |
| Six MR scripts could not be decompiled | `findings/int2ssl.md`; `findings/mutants-rising.md` | Tool limitation and exact names retained; no source-based conclusion about those scripts. |
| Unofficial Patch unused source scripts and templates | `findings/unofficial-patch.md` | Maintainer-only disposition. Confirm active-file use before treating similar findings as defects. |

## Research folders

### `_research/extract/INDEX.tsv` inventory

The index has 833 sections. It is a search aid, not a quality ranking or a complete requirements list. It has no blank topic cells; `skip` is an explicit tag. The generated tags can be noisy, and the `fo1` field only records Fallout 1 mentions as well as content.

| Topic or metadata | Sections | Coverage decision |
|---|---:|---|
| `data-config` | 264 | Broadly represented in `references/data-and-config.md`. Inspect only uncovered parser/format rules that change a modder decision; preserve binary format details as research unless a current task needs them. |
| `script-model` | 144 | Covered by `references/script-model.md`; inspect the leftover high-trust lifecycle and link rules against source. |
| `ssl-language` | 138 | Covered by `references/ssl-language.md` and `references/ssl-compiler.md`; source-check novel rules before promotion. |
| `sfall-ce` | 131 | Covered by engine references and generated indexes; keep support claims source-backed. |
| `tools` | 124 | Do not copy the catalog as a required toolkit. Use it only to identify a specific tool needed for a requested binary format or workflow. |
| `dialogue-msg` | 99 | Covered by `references/dialogue-and-msg.md` and its bundled validators; inspect new lookup and parser edges. |
| `recipes` | 60 | Guides the next recipe priorities: NPC and dialogue, quest state, trader, map exit, variables, and item behavior. Old steps remain leads, not instructions. |
| `pitfalls` | 49 | Compare against the current references and integrate only unique, verified risks. |
| `skip` | 196 | No skill destination unless a section contains a transferable Fallout 2 fact. The broad skip tag is not proof of irrelevance. |
| `trust=high / medium / low` | 685 / 136 / 12 | Prefer high-trust source sections for candidate facts. Medium/low sections can reveal user tasks or pitfalls but require source verification. |
| Source counts | 663 `fallout2-docs`, 148 `scraped-docs`, 22 `sfall-docs` | Read current implementation source as the authority for engine behavior; do not copy source prose into the skill. |

This inventory is not the final section-by-section coverage pass. Next inspect unconsumed high-trust `pitfalls`, `recipes`, and topic-tagged sections that do not map to a current reference. Do not spend tokens cataloguing every tool listing or bulk binary-format section without a concrete modder need.

| Research area | Keep or transfer |
|---|---|
| `_research/extract/` and `_research/corpus/` | Raw source material. Do not copy into the shipped skill. Preserve the topic index for build refreshes while its source corpus is available. |
| `_research/phase1` to `phase5b` notes | Use as evidence for generated assets and source-backed references. Transfer only conclusions needed for later refresh or auditing. Existing durable records include `skill-build/hook-source-audit.md`, `skill-build/method-learnings.md`, `skill-build/api-details.json`, and `findings/`. |
| `_research/checkpoints/` | Large session checkpoints are handoff history, not runtime guidance. Do not bulk-commit them. Promote unique decisions and evidence into the plan, authoring spec, method learnings, or a focused audit record. |
| `_research/phase6/notes.md` and reports | Dialogue checker decisions are in the reference, tests, and handoff. The Mutants Rising reports are useful historical baselines and should be retained under `skill-build/reports/phase6/` with their date and stale-report warning. |
| `_research/phase6/data-config-notes.md` | Working source notes. Fold confirmed rules into `references/data-and-config.md`; retain unresolved edges in the plan until closed. |
| `_research/findings-recheck`, `_research/findings-repro`, `_research/decomp-test`, `_research/compile-test` | Keep scripts and reproducible fixtures needed to audit tool behavior. Promote only minimal fixtures into `skill-build/tests/` or `skill-build/samples/`. Preserve helpers; do not delete useful tooling. |
| `_research/mr-decompiled/` and other bulk mod outputs | Research-only generated data. Do not move into the skill. Keep concise findings and project maps in tracked `findings/` and project references. |
| `_research/issues/` | Issue capture is evidence, not an authority. Keep only the issue facts that change skill guidance, and source-check them before promotion. |

## Handoff gate

Before finalizing the main `SKILL.md`:

1. Enumerate every bullet in `findings/little-known-facts.md` and every actionable finding in the project files.
2. Verify its status against current source or a reproducible test.
3. Record the exact skill section, build record, project-only disposition, or reason for omission.
4. Search the completed references for stranded high-impact facts, including the `int2ssl` cases, CE-only script failures, hook argument differences, data-index stability, and validation recovery rules.
5. Review the untagged and partially used sections in `_research/extract/INDEX.tsv`. Integrate useful task knowledge or state why it does not belong in the skill.
6. Preserve useful build tools and necessary fixtures. Do not copy bulk extracts, test output, or transcripts into the runtime skill.

This pass is not complete yet. Update the status rows as references are finished, then close the gate in the final build phase.
