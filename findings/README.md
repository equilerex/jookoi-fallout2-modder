# What building this skill revealed

Findings about the projects we read and tested while building the skill. One file per project, written so it can be posted to that project later. Not part of the skill.

`little-known-facts.md` is different: facts that guides and docs get wrong or leave out, collected for a later guide for modders.

| Project | File | Worth reporting |
|---|---|---|
| Mutants Rising 0.0.3 | [mutants-rising.md](mutants-rising.md) | a game over after stealing on CE, two scripts that stop on CE, smaller script and text errors |
| Fallout 2 Community Edition | [fallout2-ce.md](fallout2-ce.md) | `init_hook` stops scripts, sfall switches without a counterpart |
| Fallout 2 reverse-engineered source | [fallout2-re.md](fallout2-re.md) | `.msg` field parser boundary write; `skill_contest` and `roll_dice` are registered stubs |
| int2ssl (decompiler) | [int2ssl.md](int2ssl.md) | swaps `and` and `or` in one case, reproduced with a small script |
| Unofficial Patch | [unofficial-patch.md](unofficial-patch.md) | nothing serious, 2 unused scripts and 8 templates do not compile |

Nothing to report so far: Sonora (100 of 100 sampled scripts decompile and recompile identically), the Restoration Project (not checked yet), sfall, sslc.

## Rules

- **Only checked findings.** Each one names its level:
  - `reproduced`: shown by running a tool or a small test
  - `source`: read in the script or data and in the engine source, not seen in game
- Guesses and unfinished checks go under "Not settled", never in the main list.
- Name the version or commit, the file, what happens, why, and a fix where we have one.
- No code copied from a project beyond the few lines a finding needs.
- **Nothing here was tested in game.** Play through a finding, or say clearly that nobody did, before posting it.
- Check the newest version of the project first. It may be fixed already.
- The owner posts findings. Agents never do.
