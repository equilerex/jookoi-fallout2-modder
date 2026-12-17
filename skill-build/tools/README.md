# Build tools

Everything used to build the skill, kept so it can be refreshed for new engine versions. The skill itself never needs these.

The scripts expect one workspace folder that holds the source clones (`fallout2-ce/`, `sfall/`, `sslc/`, `fallout2-docs/`, ...) and a `_research/` folder for output. Default: the folder above this repo. Set `F2_WORKSPACE` to use another one.

| Tool | Does |
|---|---|
| `../ce_matrix.py <workspace> [--check]` | builds `api-index.tsv` and `macro-index.tsv` from the engine sources. Manual decisions: `../matrix_overrides.csv` |
| `find_thin_handlers.py <workspace>` | lists CE handlers that do almost nothing, to find stubs the generator missed |
| `split_docs.py`, then `index_docs.py` | splits the guides and docs into sections and writes `INDEX.tsv` with topics. Manual topics: `topic_overrides.tsv` |
| `fetch_issues.sh` | fetches the GitHub issues listed in `selected.tsv` with `gh`. `issue_classes.txt` holds the manual sorting |
| `check_names.py <file.md> ...` | checks that every function, hook and macro named in a reference exists |
| `index_findings.py [repo_root] [--refs NAME]` | fills the `skill_files` column of `findings/fork-session-ledger.tsv` (skill and docs files that mention the row's names). `--refs NAME` lists every mention of a name |
| `check_hooks.py [repo_root] [--expected-count N]` | checks hook table columns, unique ids/names, sources, API detail names/numbers, and known special cases |
| `check_graph_page.js <page.html> --shots <dir> [--folder <project>]` | loads the dependency graph page in headless Chrome or Edge with the network off; checks drag, search, filters, quest chains, save and reload, and writes screenshots |
| `build_demo_graph.js <graph.json> <id> <title>` | rebuilds the viewer's example graph (`docs/examples/<id>.json.gz`, served by Pages; list it in `index.json`) from an export of a Fallout 2 install, with all game text removed |
| `rebuild_demo_graphs.js [id ...]` | rescans every example in `docs/examples/index.json` using `demo_graphs.local.json` and rewrites `docs/examples/*.json.gz` |
| `build_brand_art.js` | writes the README art in `docs/`: banner, logo, divider, icons. Edit the script, not the SVG |
| `build_engine_differences.js` | writes `docs/sfall-vs-ce.md` from the indexes and the facts file. Run after either changes |
| `check_doc_samples.py [file.md ...]` | compiles the SSL samples as printed in the references. Run after every edit of a sample |
| `check_call_sites.py <fallout2.exe> <define_extra.h> <sfall_script_hooks.h>` | proves that the `RMOBJ_*` constants are call return addresses, shows which ones CE knows, and lists every call without a constant |
| `dat2.py` | lists and extracts files from Fallout 2 `.dat` archives, read only. Never extract game files into this repo |
| `build_mod_script_table.py` | builds the table of a mod's scripts with name, description, maps, area and text file. Source of `assets/project-mutants-rising-scripts.tsv` |
| `check_signatures.py` | compares arguments and return types in `api-index.tsv` with what the compiler accepts. Run after every index refresh |
| `script_refs.py` | shows which scripts the maps and prototypes of a mod use, and which nothing uses |
| `int_describe.py` | describes a compiled script from its opcodes and strings, for scripts the decompiler cannot read |
| `run_roundtrip.py` | decompiles a random sample of `.int` files, recompiles and compares them |
| `mutate_compare.py` | changes one thing in decompiled scripts and checks that the compare notices |
| `run_up_compile.py` | compiles a sample of Unofficial Patch scripts on a copy |
| `run_ce_false_positives.py` | runs `check_ssl.py` on CE's own test scripts. An error there is a real problem or a bug in the check |
| `run_mod_scan.py` | `.int`-only checks over a whole mod |
| Shipped `scripts/validate_mod.py` | whole-mod `.int` scan for users; adds a cross-script warning when CE/sfall hook execution order can differ. `run_mod_scan.py` remains the compact build/research scanner. |
| Shipped `scripts/audit_mod.py` | one-command release audit: runs `validate_mod.py` with the selected release root, exports graph placement data, and joins findings into a triage Markdown report. Both scans run independently; partial outputs are retained and incomplete steps are marked. In this variant, `ce` targets the sfall-aligned CE fork. Graph placement is static and does not prove runtime reachability. |
| `run_msg_hash_check.py` | proves that `msg_lint.py` changes no file |
| Shipped `scripts/msg_lint.py` | checks `.msg` syntax, IDs and field limits; `--report-md` adds numbered source context and rerun guidance. Continues after bad IDs and uses marked best-effort recovery after delimiter damage. |
| `../tests/test_validators.py` | unit tests. Set `F2_WORKSPACE` to include the ones that need the clones |
| Shipped `scripts/msg_compare.py` | compares `.msg` file and ID coverage across language folders, using English by default. Its Markdown report includes English text/audio or nearby source lines for review. It compares recoverable entries after malformed data and labels those results provisional. |
| `spikes/` | first experiments with the `.int` format and compile flags. Kept as a record, `check_ssl.py` and `decompile.py` in the skill replace them. `flags.py` and `audit.py` expect decompiled scripts in `mr/ssl` under the current folder |

## Refresh for a new engine version

1. Update the clones and note the new commits.
2. Run `ce_matrix.py <workspace> --check`. A failed check means the source changed shape or a number needs a new look. Find out which before changing the check.
3. Run the unit tests, `run_ce_false_positives.py` and `run_roundtrip.py`.
4. Run `git diff` on the two TSV files. That is the list of what changed for script authors.
5. Run `find_thin_handlers.py` and read the new hits in the source.
6. Search the skill references for every name that was removed or changed status, and update them.
7. Update the pinned commits in the skill.

## Rebuilding the example graphs

`node rebuild_demo_graphs.js` rescans and rewrites all of `docs/examples/` (pass ids to limit). Set this machine's folders once: copy `demo_graphs.local.example.json` to `demo_graphs.local.json` (ignored by git).
