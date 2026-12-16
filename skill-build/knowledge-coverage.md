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

## Existing findings

| Source | Current skill destination | Status |
|---|---|---|
| `findings/little-known-facts.md`, language/compiler | `references/ssl-language.md`; `references/review-checklist.md` for decompiler risks | Partial. Verify every bullet individually during the coverage pass. Known items include operator precedence, `not` binding, `floor` rounding, optimizer removal, and `int2ssl` operator/short-circuit hazards. |
| `findings/little-known-facts.md`, event timing | `references/script-model.md`; `references/review-checklist.md` | Partial. Verify every timing and unreachable-event claim against the final references. |
| `findings/little-known-facts.md`, script numbers and variables | `references/script-model.md`; `references/data-and-config.md` | Partial. `scripts.lst` limits and positional GAM rules are present. Check remaining cross-index and variable-range differences. |
| `findings/little-known-facts.md`, sfall/CE | `references/sfall-on-ce.md`; `references/engine-choice.md`; generated `assets/hooks.tsv` and `assets/api-index.tsv` | Partial. Hook differences must remain in the table or be directly routed to it. |
| `findings/little-known-facts.md`, dialogue and messages | `references/dialogue-and-msg.md`; `scripts/msg_lint.py`; `scripts/msg_compare.py` | Mostly integrated. Verify each fact and rerun after parser changes. |
| `findings/little-known-facts.md`, data and config | `references/data-and-config.md` | Integrated and source-reviewed against current original, CE, and sfall code. No runtime test. |
| `findings/fallout2-ce.md` | Primarily the sfall/CE, engine-choice, script-model, SSL, and review references | Partial. Per-finding map still required. |
| `findings/fallout2-re.md` | `references/dialogue-and-msg.md` | Integrated for message buffer boundary and registered stubs. |
| `findings/int2ssl.md` | `references/ssl-language.md`; future `references/review-checklist.md` and decompiler workflow | Partial. Operator swap and lost short-circuit semantics are covered in build notes; ensure the user-facing decompile/review path exposes them. Six non-decompilable scripts are a tool limitation, not an engine rule. |
| `findings/mutants-rising.md` | `references/project-mutants-rising.md`; `references/project-compat-audit.md` | Project-specific. Confirm the three serious compatibility issues and known leftovers are represented without generalizing Mutants Rising settings. |
| `findings/unofficial-patch.md` | No general skill destination unless a reusable defect emerges | Project-specific audit. Keep RPU/UP scope at the planned review step. |

## Research folders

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
