# Reqflow

[中文文档](README.zh-CN.md)

Reqflow is a project-agnostic Agent Skill for requirement-driven delivery: capability-aware registration, triage, implementation coordination, verification, cancellation/suspension, completion, and archival. It also coordinates parallel development sessions that use Git worktrees, fixed ports, and isolated databases. An optional Python-standard-library CLI adds locked, validated, atomic Markdown writes.

The skill contains no project name, business schema, credential, or vendor-specific path. Each adopting project supplies those details through `.reqflow.yml` and its own instructions.

## Why

A requirement is not complete merely because implementation or compilation finished. Reqflow keeps acceptance evidence, document ownership, and environment isolation explicit, especially when several agents work in parallel.

## Features

- Existing-capability checks before registration; only genuine gaps become requirements
- Requirement deduplication and coordinator-assigned IDs
- Risk-appropriate admission, optimization advice, and acceptance gates
- Separate development-complete, external-acceptance, completed, suspended, and cancelled states
- Coordinator-session ownership of active, completed, and pending/cancelled pools
- Optional CLI with file locking, locked ID allocation, structural validation, and atomic rollback
- Root and module instruction discovery
- Automatic three-way worktree/session recommendations before development starts
- Explicit worktree/session binding and fixed-resource checks
- Guards against implicit diff copying, process termination, port switching, and database fallback
- Read-only `check` and `doctor` operations
- No automatic commits, merges, pushes, publication, or destructive database operations

## Repository layout

```text
skills/reqflow/
├── SKILL.md
└── references/
    ├── workflow.md
    ├── multi-session.md
    └── cli.md
scripts/reqflow.py
templates/
├── requirements-pool.md
├── requirements-pool-completed.md
└── requirements-pool-pending-cancelled.md
examples/reqflow.yml
tests/
├── scenarios.md
└── test_reqflow.py
README.md
README.zh-CN.md
LICENSE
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
if [ ! -e ~/.agents/skills/reqflow ] && [ ! -L ~/.agents/skills/reqflow ]; then
  ln -s /absolute/path/to/reqflow-skill/skills/reqflow ~/.agents/skills/reqflow
fi
```

Restart the runtime if it does not automatically reload its skill catalog.

### Optional requirement-pool CLI

For a new Markdown pool setup, copy the CLI and templates without overwriting existing project files:

```bash
mkdir -p scripts docs
if [ ! -e scripts/reqflow.py ]; then
  cp /path/to/reqflow-skill/scripts/reqflow.py scripts/
fi
for file in requirements-pool.md requirements-pool-completed.md requirements-pool-pending-cancelled.md; do
  if [ ! -e "docs/$file" ]; then
    cp "/path/to/reqflow-skill/templates/$file" docs/
  fi
done
```

The CLI targets macOS/Linux through `fcntl` and uses the exact Chinese status names and section markers supplied by the templates. See `skills/reqflow/references/cli.md` before adapting an existing document format.

## Configure

Copy `examples/reqflow.yml` to `.reqflow.yml` and adjust it. Requirement document paths are relative to the repository root. Worktree paths are relative to that root; `.` means the main worktree.

```yaml
version: 1
requirements:
  active: docs/requirements-pool.md
  completed: docs/requirements-pool-completed.md
  pending_cancelled: docs/requirements-pool-pending-cancelled.md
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
| `requirements.pending_cancelled` | Optional in prompt-only mode; required by the bundled CLI. Stores cancelled and suspended requirements with their history. |
| `requirements.coordinator` | Required when `sessions` is enabled and when using the CLI; must name one configured session. Without `sessions`, the current single session coordinates prompt-only workflows. |
| `sessions.command` | Required when sessions are enabled. Reqflow calls exactly `<command> <session> print`; the project must provide that read-only contract. |
| `sessions.default` | Names the default worktree/session, but never implicitly binds a nonstandard worktree. |
| `sessions.names`, `sessions.worktrees` | Required together. Every configured session has one worktree path; worktree paths are relative to the repository root. |

The session command is project-owned. Printing configuration alone never proves isolation. Projects without parallel sessions can omit the entire `sessions` mapping: the current single development session needs no session binding or command. They can still use confirmed worktree-only code isolation while sharing runtime resources sequentially; only independent session runtime resources require additional configuration.

The project's instructions remain authoritative for build commands, test commands, state names, document format, and risk-specific acceptance rules. Reqflow stops rather than inventing missing configuration. When the CLI is enabled, all pool writes use it and `check` runs after every write; direct Markdown edits must not bypass its lock and validation. Before implementation, read both root instructions and the instructions of every affected module.

## Use

Natural-language requests can trigger the skill automatically:

- “Register this requirement.”
- “Start REQ-42 in s1.”
- “Run the completion gate for REQ-42.”
- “Run reqflow doctor without changing anything.”

Kimi Code also supports manual invocation:

```text
/skill:reqflow doctor
/skill:reqflow check
/skill:reqflow register <requirement description>
/skill:reqflow update-status REQ-42 to suspended
/skill:reqflow complete REQ-42
```

Each operation performs only the requested phase and its prerequisites. See `skills/reqflow/references/workflow.md` and `skills/reqflow/references/multi-session.md` for the exact gates.

### Environment recommendations

`start` includes a read-only environment assessment with three possible recommendations:

- **Current worktree + current session** when no concrete code or runtime isolation need exists.
- **Independent worktree + current session** for code, branch, or dependency isolation when runtime resources can still be shared sequentially.
- **Independent worktree + independent session** for simultaneous services or actual port, database, runtime, or shared external-effect isolation.

Every recommendation includes observed evidence, expected benefit and setup/maintenance cost, required resources, and the next action. Task size and duration alone do not justify isolation. An explicit user environment selection is preserved while conflicts and missing resources are reported.

## Safety model

A recommendation is not authorization to create a worktree or establish/change a session binding. After the user confirms a concrete plan using configured or explicitly selected values, Reqflow may perform exactly that operation. Read-only verification of an existing configured binding needs no rebinding confirmation. `sessions.worktrees` supplies the worktree path but has no branch/base field; branch/base comes from other explicit project instructions or user selection before creation.

Reqflow treats vague urgency as insufficient authorization. Creation/binding confirmation does not extend to copying uncommitted changes, stopping an identified process, mutating Git history, publishing a repository, allocating dynamic ports, selecting another database, or touching external resources.

A port conflict blocks only the affected service. Independent tests may continue after session and database binding is safe, but their success does not prove that the blocked service or end-to-end flow was verified.

## Verification

Run the CLI suite with `PYTHONDONTWRITEBYTECODE=1 python3 tests/test_reqflow.py -v`. It uses temporary directories for concurrent registration, coordinator enforcement, state migration, validation, archival, and rollback checks.

`tests/scenarios.md` contains repeatable pressure scenarios for premature archival, unsafe session shortcuts, concurrent registration, missing evidence, environment recommendations, and creation authorization. It also contains manually recorded baseline and skill-guided observations; the scenario document is not a self-running test suite or a transcript archive.

## License

MIT. See `LICENSE`.
