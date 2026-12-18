# Multi-session isolation

A skill coordinates checks; the project's scripts and guards enforce actual isolation. When sessions are enabled, fixed session names, worktrees, ports, and schemas are required instead of dynamic allocation.

## Assess before starting

Before binding or creating an environment, assess the requirement being started through read-only inspection. Present this five-part result in order, including when recommending no change:

1. **Recommendation:** current worktree + current session, independent worktree + current session, or independent worktree + independent session. When the user explicitly selected an environment, present that selected target here.
2. **Evidence:** observed facts that determine the recommendation, including any mismatch with the selected target.
3. **Benefit/cost:** expected isolation benefit and setup/maintenance cost, including isolation lost by an explicit selection.
4. **Required resources:** the relevant configured worktree, session, command, ports, schemas, and other project resources.
5. **Next action:** the exact binding or creation operations. A creation proposal names the worktree path, branch/base, session, and binding changes, with their configured or explicitly selected sources. If any value is missing, request it instead of asking for creation confirmation. Wait for confirmation before creation or a new/changed binding; read-only verification of an existing configured binding is exempt.

Choose the recommendation from these conditions:

| Observable conditions | Recommendation for the requirement being started |
|---|---|
| No unrelated changes to preserve, parallel code work, branch/dependency isolation, simultaneous runtimes, or shared-state isolation need | Current worktree + current session |
| Unrelated changes must be preserved, code tasks will run in parallel, or branch/dependency isolation is needed; services can run sequentially without port, database, or external-effect isolation | Independent worktree + current session |
| Services must run simultaneously, or fixed ports, business/test schemas, runtime dependencies, or shared external effects require isolation | Independent worktree + independent session |

Related uncommitted changes belonging to the same requirement support staying in the current environment. Task size and expected duration alone do not change the recommendation. A stated simultaneous-runtime requirement triggers the third row; do not convert it to sequential execution to make the current environment acceptable.

Reuse the current session with an independent worktree only when its resources can be shared sequentially and the worktree can receive an explicit binding under the project configuration.

Without configured `sessions`, “current session” means the current single development session, which remains the coordinator and needs no session binding or session command. Omitting `sessions` is not a missing-configuration blocker for a current-environment or worktree-only recommendation. Worktree-only isolation uses the confirmed path/branch/base creation with no binding step and shares the current runtime resources sequentially. If independent session runtime resources are required but unavailable, report that blocker.

If evidence is insufficient, recommend the current environment by default, distinguish confirmed facts from missing information, and remain read-only. Do not create, establish/change a binding, or record the requirement as in progress until the evidence is resolved; read-only inspection may continue.

If the user explicitly selected an environment, preserve that selection and report isolation mismatches, conflicts, and missing resources rather than silently changing it. Existing configured bindings and safety checks proceed without redundant confirmation. An up-front instruction counts as concrete confirmation only when it names the exact worktree path, branch/base when creation is needed, session, and requested creation/binding operations. A bare session name neither authorizes creation nor supplies missing values. Preserving a selection never overrides port, process, binding, or other stop gates.

Missing configuration does not change the appropriate isolation model: give the corresponding recommendation, list the exact missing session, command, worktree binding, or resources, and remain read-only without an in-progress pool write. Never invent configuration to complete the recommendation. The standard `sessions.worktrees` mapping supplies a worktree path but no branch/base field; take branch/base from other explicit project instructions or user selection. If path or branch/base is absent, report that gap instead of choosing your own.

A recommendation is not authorization to create a worktree or establish/change a session binding. Perform either only after the user confirms the concrete proposed operation, or has already requested those exact operations up front; “handle it yourself” is insufficient. Confirmation of creation and binding does not authorize copying changes, stopping processes, changing Git history, dynamic ports, another database, or external effects.

## Bind before starting

1. Resolve the repository root, current branch, worktree list, and working-tree status without changing them.
2. Match the confirmed target worktree to `.reqflow.yml`; never rebind the current worktree as a substitute for the target. A nonstandard or feature worktree has no implied session: obtain an explicit binding to an available configured session.
3. Run `<command> <session> print` using the configured command and explicit target session. Confirm API, frontend, business database, and test database resources all belong to that same session. The project must provide this read-only command contract; do not guess alternate arguments or a binding subcommand.
4. If the required configured worktree is absent, confirm its configured path, explicitly selected branch/base, and creation authorization before creating it. Never copy uncommitted changes or local sensitive configuration as an implicit setup step.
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
