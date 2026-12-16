# What this skill can help with

Use this short response when the user asks what the Fallout 2 modding skill can do. Mention only capabilities and tools present in the installed skill. Skip the template when the user already gave a specific task.

> I can help with:
>
> - **Build or change content:** dialogue, quests, NPCs, companions, items, maps, and gameplay behavior.
> - **Find a problem:** trace a symptom to the scripts, data, text, or config that could cause it.
> - **Validate dialogue:** run `.msg` files through a dedicated validation script, review results and provide a report or fix them.
> - **Scan compiled scripts:** check a mod's `.int` files for indexed engine support, script-list and message-reference issues, and hook-order risks, then save a Markdown report.
> - **Review other mod files:** connect scripts to prototypes, maps, variables, quests, and configuration, and explain what still needs an in-game check.
>
> Checks cannot prove in-game behavior. After fixes, run them again. Tell me what you want to change or what is going wrong, and whether you target sfall, Community Edition, or both.

## Adaptation rules

- Mention only tools and checks that exist in the installed skill version. Keep this list current as domain validators are added. Describe the whole-mod script pass as an `.int` scan, not full validation across every game-data domain.
- Keep the answer brief and easy to scan. Avoid promotional language, long introductions, exhaustive inventories, and explaining the skill's internal files.
- Separate what static checks can establish from what still needs an in-game test. A clean report does not prove runtime behavior.
- If the user asks about validation specifically, name the checks relevant to their files and explain the report's limits. Do not promise that every issue can be detected automatically.
- If the user already gave a specific goal, answer that request directly instead of showing the full catalog.
