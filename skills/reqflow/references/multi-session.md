# Multi-session isolation

A skill coordinates checks; the project's scripts and guards enforce actual isolation. When sessions are enabled, fixed session names, worktrees, ports, and schemas are required instead of dynamic allocation.

## Bind before starting

1. Resolve the repository root, current branch, worktree list, and working-tree status without changing them.
2. Match the current worktree to `.reqflow.yml`. A nonstandard or feature worktree has no implied session: obtain an explicit binding to an available configured session.
3. Run `<command> <session> print` using the configured command and explicit session. Confirm API, frontend, business database, and test database resources all belong to that same session. The project must provide this read-only command contract; do not guess alternate arguments.
4. If the required worktree is absent, ask for explicit creation authorization. Never copy uncommitted changes or local sensitive configuration as an implicit setup step.
5. If the user explicitly authorizes copying named changes, limit the operation to those files, check the destination first, and preserve both working trees. General urgency is not that authorization.

## Ports and processes

- Check before starting and do not start duplicate services.
- When a port is occupied, report the listener and stop. Reuse it only after confirming it already serves the same worktree and session.
- Stop a process only after explicit authorization for that identified process. “Other sessions do not matter” and “handle it yourself” are insufficient.
- Never respond to a collision with random ports, a different session's database, or bypassing the standard launcher.
- A port conflict blocks only the affected service. After explicit session binding and database checks, independent tests may still run; do not claim that the blocked service was verified.

## Data and external effects

- Use only the current session's business and test schemas. Preserve test database host/name guards and never override them to make tests run.
- Database initialization must be non-destructive. Do not drop, clean, clone, or repair business data as setup.
- Keep local files, build outputs, and logs inside their own worktree. Dependency caches may be shared only when they hold no business state.
- Disable shared external side effects by default in secondary sessions. Real external acceptance needs separately authorized test resources.
- Browser cookies may be shared across ports on the same host. Use separate browser profiles when parallel applications would otherwise overwrite or reject one another's sessions.

## Doctor

`doctor` is read-only: it must not edit configuration, create worktrees or databases, install dependencies, start/stop processes, or run tests that clean data.

Report:

| Check | Pass condition |
|---|---|
| Configuration | `.reqflow.yml` exists and required paths/commands are present |
| Worktree | Current root matches an explicit session binding; report the branch as information |
| Working tree | Existing changes are reported, not copied or cleaned |
| Session resources | Print output is internally consistent for one session |
| Ports | Listeners are identified; conflicts remain blockers |
| Requirement ownership | Current session knows whether it may write the pools |

End with actionable blockers. Do not claim isolation is verified merely because a print command succeeds.
