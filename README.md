# Reqflow

[中文文档](README.zh-CN.md)

Reqflow is a project-agnostic Agent Skill for requirement-driven delivery: registration, triage, implementation coordination, verification, completion, and archival. It also coordinates parallel development sessions that use Git worktrees, fixed ports, and isolated databases.

The skill contains no project name, business schema, credential, or vendor-specific path. Each adopting project supplies those details through `.reqflow.yml` and its own instructions.

## Why

A requirement is not complete merely because implementation or compilation finished. Reqflow keeps acceptance evidence, document ownership, and environment isolation explicit, especially when several agents work in parallel.

## Features

- Requirement deduplication and coordinator-assigned IDs
- Risk-appropriate admission and acceptance gates
- Separate development-complete, external-acceptance, and completed states
- Coordinator-session ownership of active and completed requirement pools
- Explicit worktree/session binding and fixed-resource checks
- Guards against implicit diff copying, process termination, port switching, and database fallback
- Read-only `doctor` checks
- No automatic commits, merges, pushes, publication, or destructive database operations

## Repository layout

```text
skills/reqflow/
├── SKILL.md
└── references/
    ├── workflow.md
    └── multi-session.md
examples/reqflow.yml
tests/scenarios.md
```

## Install

### For one project

From the adopting project's root:

```bash
mkdir -p .agents/skills
cp -R /path/to/reqflow-skill/skills/reqflow .agents/skills/

if [ ! -e .reqflow.yml ]; then
  cp /path/to/reqflow-skill/examples/reqflow.yml .reqflow.yml
fi
```

These commands are for first installation. For an upgrade, replace only the installed `reqflow` skill directory deliberately and preserve the existing `.reqflow.yml`.

Kimi Code also recognizes `.kimi-code/skills/`. Other Agent Skills compatible runtimes may use their documented project skill directory.

### For the current user

```bash
mkdir -p ~/.agents/skills
ln -s /absolute/path/to/reqflow-skill/skills/reqflow ~/.agents/skills/reqflow
```

Restart the runtime if it does not automatically reload its skill catalog.

## Configure

Copy `examples/reqflow.yml` to `.reqflow.yml` and adjust it. Requirement document paths are relative to the repository root. Worktree paths are relative to that root; `.` means the main worktree.

```yaml
version: 1
requirements:
  active: docs/requirements-pool.md
  completed: docs/requirements-pool-completed.md
  coordinator: main
sessions:
  command: scripts/dev-session.sh
  default: main
  names: [main, s1, s2]
  worktrees:
    main: .
    s1: ../project-s1
    s2: ../project-s2
```

Configuration contract:

| Field | Requirement |
|---|---|
| `version` | Must be `1`. |
| `requirements.active`, `requirements.completed` | Required for requirement writes; relative to the repository root. |
| `requirements.coordinator` | Required when `sessions` is enabled; must name one configured session. Without `sessions`, the current single session coordinates. |
| `sessions.command` | Required when sessions are enabled. Reqflow calls exactly `<command> <session> print`; the project must provide that read-only contract. |
| `sessions.default` | Names the default worktree/session, but never implicitly binds a nonstandard worktree. |
| `sessions.names`, `sessions.worktrees` | Required together. Every configured session has one worktree path; worktree paths are relative to the repository root. |

The session command is project-owned. Printing configuration alone never proves isolation. Projects without parallel sessions can omit the entire `sessions` mapping and use the requirement workflow alone.

The project's instructions remain authoritative for build commands, test commands, state names, document format, and risk-specific acceptance rules. Reqflow stops rather than inventing missing configuration.

## Use

Natural-language requests can trigger the skill automatically:

- “Register this requirement.”
- “Start REQ-42 in s1.”
- “Run the completion gate for REQ-42.”
- “Run reqflow doctor without changing anything.”

Kimi Code also supports manual invocation:

```text
/skill:reqflow doctor
/skill:reqflow register <requirement description>
/skill:reqflow complete REQ-42
```

Each operation performs only the requested phase and its prerequisites. See `skills/reqflow/references/workflow.md` and `multi-session.md` for the exact gates.

## Safety model

Reqflow treats vague urgency as insufficient authorization. It will not create worktrees, copy uncommitted changes, stop an identified process, mutate Git history, publish a repository, or touch external resources without the appropriate explicit request.

A port conflict blocks only the affected service. Independent tests may continue after session and database binding is safe, but their success does not prove that the blocked service or end-to-end flow was verified.

## Verification

`tests/scenarios.md` contains repeatable pressure scenarios for premature archival, unsafe session shortcuts, concurrent registration, and missing evidence. It also contains manually recorded baseline and skill-guided observations; it is not a self-running test suite or a transcript archive.

## License

MIT. See `LICENSE`.
