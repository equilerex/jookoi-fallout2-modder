# Fallout 2 Unofficial Patch

Checked: `NovaRain/Fallout2_Unofficial_Patch` at `d0ddf453` (2026-12-11), the scripts in `scripts_src`, compiled with the current sslc and the sfall headers. 1252 of 1262 compile.

Level of everything here: `reproduced`.

| Scripts | Error | Note |
|---|---|---|
| `vault13/waypnt.ssl`, `ncr/waypnt.ssl` | `self_tile` is not defined (line 142) | not listed in `data/scripts/scripts.lst`, so the game does not use them. Leftovers |
| 8 scripts in `template/` | unfinished names such as `TIME_` and `TEAM_`, or missing functions such as `get_perception` | templates to fill in, probably on purpose |
