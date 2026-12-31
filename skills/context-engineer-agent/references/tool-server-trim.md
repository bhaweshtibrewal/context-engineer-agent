# Trimming the tool server load

A connected tool server adds text to the start of every session. How much depends on the tool. In Claude Code only tool names and
server instructions load at the start and the full definitions follow when a tool is used, unless the server is set to
`alwaysLoad` or tool search is off (https://code.claude.com/docs/en/mcp, read 31 Dec 2026). Other tools may load every definition.
A server that fails to start slows every session either way.

`scripts/start_context.py` lists the servers by name. The agent runs the other steps itself and shows the plan before any change.

## Plan

1. **List** every configured server: name and scope (user, project or local) only. Never print its arguments,
   headers or environment values.
2. **Count use** over a window (default four weeks; change to fit) from the usage logs: calls per server.
3. **Test start:** start each server once and note whether it comes up.
4. **Propose** one of three for each server:
   - keep: used often by many projects;
   - load per project: used, but only in one or two projects;
   - park: unused in the window, or failing to start.
5. **Show the plan** to the person who owns the settings. They apply it, or say yes before it is applied.

## Park and restore

- **Park:** save the server's full settings to a private file only its owner can read. Then remove the server from
  the active settings.
- **Load per project:** re-add it at the project scope of the projects that need it.
- **Restore all:** put every parked server back at its original scope from the saved file.
- Servers provided by hosted connectors or plugins live elsewhere. Leave them alone.

## Measure

- Starting context before and after, in tokens, from a fresh session.
- Sessions per week that called a parked server. If that is not zero, restore it for those projects.
