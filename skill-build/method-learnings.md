# Learnings for the skill-building method

What this build taught about turning large repositories and docs into a skill. Input for updating the owner's own skills, mainly `jookoi-convert-docs-to-skill`. Applied in phase 10 of the build plan, after the evals show what held up.

Add an entry when something worked, failed or cost time in a way the method did not predict. Every entry needs evidence from this build. Status: `open`, `confirmed` (evals or later phases support it), `rejected` (with the reason), `applied`.

## Where the method did not fit

The method expects one official manual, one forum and one app to apply changes to. This project had source repositories, machine-readable definitions, two engines, a compiler, and a mod without source code.

## Learnings

| # | Learning | Evidence here | Goes to | Status |
|---|---|---|---|---|
| 1 | Add "source repositories" as a source type next to manual and forum: engine source, yml and header definitions, test scripts, issue trackers, other projects that use the product | The best facts came from C++ source and `functions.yml`. The guides were secondary | convert-docs: `sources.md`, intake | open |
| 2 | Set a trust order for sources at intake. Source code and test results beat the project's own compatibility doc | The official compat doc marks `init_hook` as supported. The source says "do not implement" | convert-docs: `sources.md` | open |
| 3 | Generate the support index by joining sources by script. Manual decisions go in an overrides file with reason and source line. A `--check` mode fails when the sources change shape | 776 rows, 25 random rows checked, 0 wrong. Disagreements are listed, not hidden | convert-docs: extract phase, generalised script | open |
| 4 | Registered does not mean implemented. Read the function bodies and look for ones that do nothing | One stub was marked only by a comment, another fails only with one argument | convert-docs: verify rules | open |
| 5 | Two targets: one index with a status column per target, not parallel docs. Find a run-time check that tells the targets apart | The version number cannot do it, CE reports an sfall version | convert-docs: `skill-shape.md` | open |
| 6 | Test the toolchain round trip before designing, and compare the result, not the exit code | The decompiler hides short-circuit logic in 505 scripts, the compiler drops unused code with exit 0. Both looked "tested" in the handoff | convert-docs: a toolchain spike next to the apply-safety spike | open |
| 7 | Plan from measurements. Test the handoff's assumptions with short spikes before writing the plan | Four handoff claims were wrong. The compatibility audit turned out far smaller than expected | convert-docs: design phase. plan-review: check numbers and hypotheses by running them | open |
| 8 | Build the validators before the reference files, with a review gate between them | Pending: phases 5 to 8 show whether it paid off | convert-docs: phase order | open |
| 9 | Split the work by model: strong model plans and reviews, mid model builds one phase, small model does bulk splitting and sorting | Phase 1 (Sonnet) needed one correction. The Haiku pass was lossless on text and rough on judgement: topic tags, and a Fallout 1 flag that only meant "mentions it" | convert-docs: roles | open |
| 10 | A good phase brief has: authority order, known traps, acceptance checks with numbers, "do not loosen a check", boundaries, and "report what you are unsure about" | Both agents reported gaps and deviations unasked | convert-docs: a brief template in `assets/` | open |
| 11 | Split documents by script and prove that the joined sections equal the original | 80 documents, 812 sections, byte-identical | convert-docs: `split_docs.py` next to the PDF extractor | open |
| 12 | Save structured facts while reading the docs for prose, if a tool may need them later | Pending: `api-details.json` | convert-docs: draft phase | open |
| 13 | Keep the clones and raw captures in an unversioned umbrella folder and build in a small git repo inside it, with a commit per reviewed step | About 5 GB of clones stay out of the repo | convert-docs: gather phase, intake question | open |
| 14 | Keep the build tools with a refresh guide. The method says "update tooling: none" | Owner decision. Phase 9 tests the guide once | convert-docs: `requirements-checklist.md` | open |
| 15 | A restrictive licence needs a middle path between "stop" and "go": facts only, no copied code or text, private by default, licence check before release | CE, sfall, RPU and UP | convert-docs: scope section | open |
| 16 | Checking tools must say "not checked". Silence reads as "ok" | Phase 2: the tools list what they skipped in every report, and that exposed what phase 3 still has to verify | convert-docs: scripts section. create-skill: script rules | open |
| 17 | One data file for both the agent (grep) and the scripts, so they cannot disagree. It also removes the YAML dependency from shipped scripts | `api-index.tsv` | create-skill: script rules | open |
| 18 | Long jobs need a timeout per item, a progress line and no leftover watcher. Otherwise the owner cannot tell slow from stuck | The issue fetch was finished while its watcher kept waiting, and the owner asked if the tests hang. The round-trip runs had a timeout per file and were fine | convert-docs: brief template. create-skill: script rules | open |
| 19 | The reviewer attacks the validators with own tests, not the builder's suite. Best attack: change one thing in valid input and count how many changes go unnoticed. Always run an unchanged control group | 175 of 175 changes noticed, control 59 of 60. Own faulty scripts found one problem that was only a warning and always fails in game | convert-docs: verify phase, review gate | open |
| 20 | The builder may correct the plan, and must bring the evidence | The phase 2 agent disproved a planning claim (string-named procedures survive). The planner had misread its own test output | convert-docs: brief template | open |
| 21 | Write the ownership table before drafting: which file owns which topic, so parallel drafters link instead of repeating | Pending: phases 5 and 6 | convert-docs: `authoring-spec.md` template | open |
| 22 | Reviewer edits need the same source check as drafter text | The orchestrator replaced a wrong row with another wrong claim about `car_gas_amount`, the function doc showed it | convert-docs: verify rules | open |
| 23 | Every long-running agent keeps a notes file on disk and adds each conclusion when it is made. Do not start several large agents close to a usage limit | Three agents stopped at once on the limit. Their files survived, their conclusions existed only in transcripts and had to be dug out | convert-docs: section "Small steps, saved as you go", `authoring-spec.md` template | applied 2026-12-15 |
| 24 | Read the individual failures, not only the count. A lookup that falls back to a placeholder on both sides compares as equal | "14 scripts differ" was 1 tool error, 12 harmless and 1 real decompiler mistake (`LVC95`). The tool error could have hidden real differences (external names all read as "?") | convert-docs: verify rules. create-skill: script rules | open |
| 25 | When an agent was cut off, first have it write its notes and nothing else (one call, about a minute), then continue with fresh agents from the notes | Phase 3: 7 sections of conclusions saved in 75 seconds | convert-docs: "Small steps, saved as you go" | open |
| 26 | Keep the defects found in the sources themselves, one file per project, with the level of proof, separate from the skill. They are useful to the authors of those projects | Owner request. One mod audit gave 3 serious defects, 1 reproduced decompiler bug and several engine gaps | convert-docs: output of the verify phase | open |
| 27 | Check severity before writing a finding down: is the broken file used at all? | Two broken text files looked serious, neither is loaded by the game | convert-docs: verify rules | open |
| 28 | Compare sources by content before dropping one as a duplicate, and list every source file with "used", "duplicate of" or "skipped, why" | A PDF guide was missed because its title matched another guide. Found only when the owner asked how the docs are used | convert-docs: `sources.md`, extract phase | open |
| 29 | Agree a limit for checking real projects, and keep one project unread for the final test | Owner call: the mod audit was useful but expensive, and a project analysed earlier cannot test the skill fairly | convert-docs: intake, verify phase | open |
| 30 | When an agent reports back, list its background shells and stop the ones still running. Never run `cat > file` without input, it waits forever | A shell of the finished phase 4 agent sat idle for three hours. The orchestrator had told the owner that nothing hangs, after checking only the tests | convert-docs: "Small steps, saved as you go", brief template | open |
| 31 | A bug in an own checker can make findings false. Keep a register of own tool bugs, and recheck everything the old version produced before closing a row. Confirm findings meant for other people with a second method that shares no code | Four tool bugs so far. A recheck confirmed all tested findings. The first recheck script was itself wrong (40 repeated ids, really 59), so a difference means: check both sides | convert-docs: verify phase | open |
| 32 | Test generated data against the real tool, not only against other lists | A short script that compiles every function found 23 wrong rows in a reviewed table. They had made the checker skip parts of 146 scripts | convert-docs: verify phase, generated indexes | open |
| 33 | Separate one-time user setup from validator configuration, and recommend extra tools only when a specific task needs them | Phase 6.3 owner clarification: the skill is the main coding partner; editor and asset utilities are optional. The first setup draft's broad tool list was revised | convert-docs: setup/intake routing | open |
| 34 | When the product direction changes, reconcile the root skill, authoring contract, build plan, and backlog item together | The owner removed the standalone-checker requirement and moved comprehensive validation into the skill's AI-assisted workflow; the old backlog and several docs still described a separate executable | convert-docs: scope/change tracking | open |
| 35 | Compile the samples as they are printed in the document, not only the sample files next to it | The sample file was right, its copy in `engine-choice.md` did not compile. `tools/check_doc_samples.py` now tests the printed text | convert-docs: verify phase | open |
| 36 | A sample that compiles can still do nothing. Compare its shape with real, working code | The dialogue sample had no `gsay_end`, so no conversation would appear. All 368 dialogue scripts of the mod have it | convert-docs: verify phase | open |
| 37 | Rule: check every call path before confirming or removing a finding. Do not settle a code-versus-docs conflict from one comparison | Code and docs looked contradictory. The first claim (nothing matches) and the first correction (everything matches) were both wrong. Only a list of all 35 call paths settled it: 25 match, 10 differ | convert-docs: verify rules | open |
| 38 | Treat the skill as the primary implementation and context-review partner; recommend external tools only for concrete task needs, and keep comprehensive validation as a skill workflow instead of a required standalone checker | Owner direction during phase 7: coding can be done through the skill, and its future full-mod validation should add AI triage and cross-file context beyond the current focused utilities | convert-docs: tool recommendations and validation architecture | open |
| 39 | Route audits from the skill entrypoint to a short report checklist, with one evidence-rich worked row | The dialogue audit needs raw JSON/Markdown plus script, message, and attachment evidence; its one-shot plan specifies exact-call context and explicit unavailable-evidence labels | create-skill: task routing and review guidance | confirmed 2026-12-16 |

### Route by question and verify the installed package

The character target encouraged long references even for narrow tasks. The 396-line SSL guide became a 275-line language reference and a 123-line compiler reference. A compiler lookup can now read one section from the smaller file. Discover heading line numbers at read time so ordinary edits cannot stale a maintained range list.

The skill creator's validator went from 15 link-depth warnings to zero. A standalone copy with no repo checkout or local tool configuration resolved all 14 reference routes. An exact API lookup returned two lines, including the header, and the bundled linter wrote a report when called from a separate workspace.

## Tools that could move into the method

Generalise each first: no Fallout names, paths from arguments.

| Tool | General form |
|---|---|
| `tools/split_docs.py`, `tools/index_docs.py` | lossless Markdown splitter, topic index with keyword rules and manual overrides |
| `tools/fetch_issues.sh` | polite, resumable GitHub issue fetch |
| `ce_matrix.py` | too specific to move. Its pattern (join sources, overrides file, `--check`) becomes a documented recipe |
| `tools/find_thin_handlers.py` | the idea only: look for registered functions with empty bodies |

- Binary format readers: compare output with an independent method before showing it. A header offset wrong by 4 bytes gave plausible script names and "0 unreadable maps"; only an older object-aware table exposed it (graph page, 2026-12-16).
