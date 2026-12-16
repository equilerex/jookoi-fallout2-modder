<div align="center">

<h1><a href="https://equilerex.github.io/jookoi-fallout2-modder/"><img src="docs/banner.svg" alt="Fallout 2 modding toolkit, opens the live dependency graph" width="100%"></a></h1>

**Everything we know about modding Fallout 2, in one place.**<br>
For **sfall** and **Fallout 2 Community Edition** (CE).

Put together as a small favour, to help review and debug the upcoming [Mutants Rising](http://mutantsrising.info/) mod.

[![Engines: sfall and CE](https://img.shields.io/badge/engines-sfall%20%2B%20CE-4a4234)](.agents/skills/jookoi-fallout2-modder/references/engine-choice.md)
[![Licence: MIT](https://img.shields.io/badge/licence-MIT-4a4234)](LICENSE)
[![Status: work in progress](https://img.shields.io/badge/status-work%20in%20progress-4a4234)](#good-to-know)

[Dependency graph](#dependency-graph) · [The skill](#the-skill) · [sfall vs CE](docs/sfall-vs-ce.md) · [References](.agents/skills/jookoi-fallout2-modder/references/) · [Little-known facts](findings/little-known-facts.md) · [Credits](#credits)

<br>

[![The dependency graph of Fallout 2: one script selected, its links to quests and variables across towns](docs/dependency-graph.jpg)](https://equilerex.github.io/jookoi-fallout2-modder/)

<a href="https://equilerex.github.io/jookoi-fallout2-modder/"><img src="https://img.shields.io/badge/%E2%96%B6%20OPEN%20THE%20LIVE%20DEMO-c99a24?style=for-the-badge" alt="Open the live demo" height="56"></a>

<sub>Fallout 2 in the graph. The live page opens with the original Fallout 2, then load your own.</sub>

</div>

## What you get

> [!IMPORTANT]
> **[sfall vs Community Edition: what differs](docs/sfall-vs-ce.md)**: what CE lacks, what only half works, what behaves differently, and where the documentation falls short. We have not found an overview like it elsewhere.

<table>
<tr>
<td align="center" width="25%" valign="top"><a href="#dependency-graph"><img src="docs/icon-graph.svg" alt="" width="64"><br><b>Dependency graph</b></a><br><sub>See how scripts, quests, variables and dialog connect</sub></td>
<td align="center" width="25%" valign="top"><a href="#the-skill"><img src="docs/icon-skill.svg" alt="" width="64"><br><b>The skill</b></a><br><sub>Let an AI agent help you mod without making things up</sub></td>
<td align="center" width="25%" valign="top"><a href=".agents/skills/jookoi-fallout2-modder/references/"><img src="docs/icon-references.svg" alt="" width="64"><br><b>References</b></a><br><sub>Scripting, dialog, engines and data files</sub></td>
<td align="center" width="25%" valign="top"><a href="findings/little-known-facts.md"><img src="docs/icon-facts.svg" alt="" width="64"><br><b>Little-known facts</b></a><br><sub>What the guides get wrong or leave out</sub></td>
</tr>
</table>

### Good to know

> [!NOTE]
> Work in progress. The checks read files. None of the findings were tested by playing the game.

<p align="center"><img src="docs/divider.svg" alt="" width="100%"></p>

## Dependency graph

**[Open the live page](https://equilerex.github.io/jookoi-fallout2-modder/)**. It opens with the original **Fallout 2** loaded as an example (names and connections, game text replaced by a © mark). Then pick your own game or mod folder.

Ready-made examples: [Fallout 2](https://equilerex.github.io/jookoi-fallout2-modder/?example=fallout2) · [Restoration Project](https://equilerex.github.io/jookoi-fallout2-modder/?example=restoration) · [Fallout Sonora](https://equilerex.github.io/jookoi-fallout2-modder/?example=sonora) · [Olympus 2207](https://equilerex.github.io/jookoi-fallout2-modder/?example=olympus)

It works with **compiled mods and source repositories**:

| You have | What happens |
|---|---|
| Compiled `.int` scripts, loose or inside `.dat` files | read directly, no decompiling |
| Source `.ssl` scripts, on the command line | compiled first when nothing is compiled yet. Needs [Python](https://www.python.org/) and the `sslc` compiler |
| Source `.ssl` scripts only, in the browser | a browser cannot compile, so you get includes and name matches, with a notice |

| | |
|---|---|
| **Connections** | quests, the variables that drive them, towns, maps and dialog text |
| **Finding things** | search, filters by location, the path between any two things |
| **Likely faults** | dialog lines a script asks for that do not exist, and more |
| **Taking it with you** | export as `.md`, `.csv` or `.json`, or save the whole page as one file |

> [!TIP]
> Pick the folder with `fallout2.exe` and `master.dat` if you can. A mod folder alone works, with less text.

**Your files stay on your computer.** The page reads the folder in the browser and uploads nothing. To work offline, download [`dependency-graph-viewer.html`](.agents/skills/jookoi-fallout2-modder/assets/dependency-graph-viewer.html) and double-click it. The offline copy starts empty, without the example. Chrome or Edge is tested.

> [!WARNING]
> A saved copy contains your game's text. Untick "with dialog text" before you post one publicly.

<p align="center"><img src="docs/divider.svg" alt="" width="100%"></p>

## The skill

The most useful thing in this repository: [`.agents/skills/jookoi-fallout2-modder/`](.agents/skills/jookoi-fallout2-modder/).

### New to this?

| This | Does |
|---|---|
| 💬 **Chat assistant** | Answers from memory. On Fallout 2 it often invents function names or mixes up sfall and CE, and sounds sure about it |
| 🛠️ **AI agent** (Claude Code, Codex, Cursor, GitHub Copilot and others) | Works inside your folder: reads your files, runs tools, edits files |
| 📦 **Skill** | Instructions, reference tables and checking scripts an agent loads when needed. This one says which functions exist on which engine, how scripts and dialog connect, and how to check the work |

```mermaid
flowchart LR
    you["You describe<br>the problem"] --> agent["Agent reads<br>your mod"]
    skill["Skill: references<br>and checks"] --> agent
    agent --> change["Change and<br>report"]
    change --> test["You test<br>in the game"]
```

### Set it up

1. **Get an agent** that can read your files. A chat window in a browser is not enough.
2. **Copy** the whole `jookoi-fallout2-modder` folder into your mod's folder:

   | Agent | Copy to |
   |---|---|
   | Claude Code | `<your mod>/.claude/skills/jookoi-fallout2-modder/` |
   | Codex, Cursor, Copilot and most others | `<your mod>/.agents/skills/jookoi-fallout2-modder/` |

   Check your agent's documentation if it does not pick the skill up.
3. **Install [Python](https://www.python.org/)** for the checking scripts. [Node.js](https://nodejs.org/) is only needed to build graphs from the command line.
4. **Start** the agent in your mod folder and describe what you want in normal words.

### What to ask

- *"The guard says Error instead of his line. Why?"*
- *"Add a dialogue option that needs 60% Speech."*
- *"Will this script work on CE as well as sfall?"*
- *"Check the whole mod for broken dialog and give me a report."*

### Use it well

- ✅ Say what you see in the game, and which engine you play on.
- ✅ Keep a backup, or use git. Read the changes before you keep them.
- ✅ Ask *"how do you know that?"* when something sounds too neat.
- ✅ Test in the game. A passing check does not prove the quest works.

<p align="center"><img src="docs/divider.svg" alt="" width="100%"></p>

## In this repository

```text
.agents/skills/jookoi-fallout2-modder/   the skill and the dependency graph, works on its own
└── references/project-*.md              notes on specific mods, so far Mutants Rising
findings/                                facts that guides and docs get wrong or leave out
skill-build/                             how the skill is built and tested
```

No game files are included. You need your own copy of Fallout 2.

<p align="center"><img src="docs/divider.svg" alt="" width="100%"></p>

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

<sub>Fallout 2 was made by Black Isle Studios and published by Interplay. Fallout is a trademark of its current owner. This is a fan project, not affiliated with or endorsed by any of them.</sub>

## Licence

[MIT](LICENSE) for this repository's own code and text. It does not cover Fallout 2 or anything that belongs to the projects above. The libraries in `assets/vendor/` and the definitions in `assets/macro-index.tsv` (read from sfall and Community Edition headers) keep their own licences, and `assets/sfall-headers/` is sfall's own GPL-3.0 code.
