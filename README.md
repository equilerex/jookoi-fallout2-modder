# Fallout 2 modding toolkit

Everything we know about modding Fallout 2, in one place, for both **sfall** and **Fallout 2 Community Edition** (CE). Treat it as the team's reference book.

| You want to | Go to |
|---|---|
| See how your mod's scripts, quests and dialog connect | [Dependency graph](#dependency-graph). No install, runs in the browser |
| Have an AI assistant help you mod without it making things up | [The skill](#the-skill) |
| Read the reference yourself | [`references/`](.agents/skills/jookoi-fallout2-modder/references/) |
| See what the guides get wrong or leave out | [`findings/little-known-facts.md`](findings/little-known-facts.md) |

Work in progress. The checks read files. None of the findings were tested by playing the game.

## Dependency graph

A single web page. Open your game folder or mod folder in it and you get:

- quests, the variables that drive them, towns, maps and dialog text, all linked
- search, filters by location, and the path between any two things
- likely faults, such as dialog lines a script asks for that do not exist
- export of the faults or the graph (`.md`, `.csv`, `.json`), and a shareable copy of the whole page

**Your files stay on your computer.** The page reads the folder in the browser and uploads nothing.

To use it, either open the hosted page (GitHub Pages, see the link on the repository front page) or download [`dependency-graph-viewer.html`](.agents/skills/jookoi-fallout2-modder/assets/dependency-graph-viewer.html) and double-click it. Chrome or Edge is tested.

Pick the folder with `fallout2.exe` and `master.dat` if you can. A mod folder alone works, with less text.

A saved copy contains your game's text. Untick "with dialog text" before you post one publicly.

## The skill

### New to this?

- A **chat assistant** answers from memory. Ask it about Fallout 2 scripting and it will often invent function names, or mix up sfall and CE, and sound sure about it.
- An **AI agent** (Claude Code, Codex, Cursor, GitHub Copilot and others) works inside your folder. It reads your files, runs tools and edits files.
- A **skill** is a folder of instructions, reference tables and checking scripts that an agent loads when the task needs it. This one tells it which functions exist on which engine, how scripts and dialog connect, and how to check its own work.

The skill is in [`.agents/skills/jookoi-fallout2-modder/`](.agents/skills/jookoi-fallout2-modder/). It is the most useful thing in this repository.

### Set it up

1. Get an agent. You need one that can read your files. A chat window in a browser is not enough.
2. Copy the whole `jookoi-fallout2-modder` folder into your mod's folder:

   | Agent | Copy to |
   |---|---|
   | Claude Code | `<your mod>/.claude/skills/jookoi-fallout2-modder/` |
   | Codex, Cursor, Copilot and most others | `<your mod>/.agents/skills/jookoi-fallout2-modder/` |

   Check your agent's documentation if it does not pick the skill up.
3. Install [Python](https://www.python.org/) for the checking scripts. Install [Node.js](https://nodejs.org/) only if you want to build graphs from the command line.
4. Start the agent in your mod folder and describe what you want in normal words.

### What to ask

- "The guard says Error instead of his line. Why?"
- "Add a dialogue option that needs 60% Speech."
- "Will this script work on CE as well as sfall?"
- "Check the whole mod for broken dialog and give me a report."

### Use it well

- Say what you see in the game, and which engine you play on.
- Keep a backup, or use git. Read the changes before you keep them.
- Ask "how do you know that?" when something sounds too neat.
- Test in the game. A passing check does not prove the quest works.

## In this repository

| Folder | Holds |
|---|---|
| `.agents/skills/jookoi-fallout2-modder/` | the skill and the dependency graph. Works on its own |
| `.agents/skills/jookoi-fallout2-modder/references/project-*.md` | notes on specific mods, so far Mutants Rising. More can be added |
| `findings/` | facts that guides and docs get wrong or leave out |
| `skill-build/` | how the skill is built and tested. Only needed to change it |

No game files are included. You need your own copy of Fallout 2.

## Credits

The facts here were read from the work of others. Thank you.

| Project | What we took from it |
|---|---|
| [Fallout 2 Community Edition](https://github.com/alexbatalov/fallout2-ce) and [the reverse-engineered source](https://github.com/alexbatalov/fallout2-re), Alex Batalov and contributors | engine behaviour, file formats, supported functions |
| [sfall](https://github.com/sfall-team/sfall), the sfall team | extended functions, hooks and their documentation |
| [sslc](https://github.com/sfall-team/sslc) and [Sfall Script Editor](https://github.com/phobos2077/sfall_script_editor) | the SSL language and compiler |
| [int2ssl](https://github.com/falltergeist/int2ssl) | decompiling scripts, the compiled script format |
| [fallout2-docs](https://github.com/rotators/fallout2-docs) and [fallout-tools](https://github.com/rotators/fallout-tools), the Rotators | reference documentation |
| Community guides and tutorials, including Vault-Tec Labs | how modders actually work, and where they get stuck |
| [Mutants Rising](https://github.com/Tygernoot/fo2-mutantsrising) | the large real mod we tested against |
| [Sigma.js](https://www.sigmajs.org/) and [Graphology](https://graphology.github.io/) (MIT) | drawing the graph. [Licences](.agents/skills/jookoi-fallout2-modder/assets/vendor/sigma-and-graphology-LICENSES.txt) |

Fallout 2 was made by Black Isle Studios and published by Interplay. Fallout is a trademark of its current owner. This is a fan project, not affiliated with or endorsed by any of them.

## Licence

[MIT](LICENSE) for this repository's own code and text. It does not cover Fallout 2 or anything that belongs to the projects above. The libraries in `assets/vendor/` and the definitions in `assets/macro-index.tsv` (read from sfall and Community Edition headers) keep their own licences.
