# Build tools

Everything used to build the skill, kept so it can be refreshed for new engine versions. The skill itself never needs these.

The scripts expect one workspace folder that holds the source clones (`fallout2-ce/`, `sfall/`, `sslc/`, `fallout2-docs/`, ...) and a `_research/` folder for output. Default: the folder above this repo. Set `F2_WORKSPACE` to use another one.

| Tool | Does |
|---|---|
| `../ce_matrix.py <workspace> [--check]` | builds `api-index.tsv` and `macro-index.tsv` from the engine sources. Manual decisions: `../matrix_overrides.csv` |
| `find_thin_handlers.py <workspace>` | lists CE handlers that do almost nothing, to find stubs the generator missed |
| `split_docs.py`, then `index_docs.py` | splits the guides and docs into sections and writes `INDEX.tsv` with topics. Manual topics: `topic_overrides.tsv` |
| `fetch_issues.sh` | fetches the GitHub issues listed in `selected.tsv` with `gh`. `issue_classes.txt` holds the manual sorting |
| `spikes/` | first experiments with the `.int` format and compile flags. Kept as a record, `check_ssl.py` and `decompile.py` in the skill replace them. `flags.py` and `audit.py` expect decompiled scripts in `mr/ssl` under the current folder |

## Refresh for a new engine version

1. Update the clones and note the new commits.
2. Run `ce_matrix.py <workspace> --check`. A failed check means the source changed shape or a number needs a new look. Find out which before changing the check.
3. Run `git diff` on the two TSV files. That is the list of what changed for script authors.
4. Run `find_thin_handlers.py` and read the new hits in the source.
5. Search the skill references for every name that was removed or changed status, and update them.
6. Update the pinned commits in the skill.
