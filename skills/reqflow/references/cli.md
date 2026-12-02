# Optional Reqflow CLI

The bundled `scripts/reqflow.py` is a reference implementation for Markdown requirement pools. It uses only the Python 3 standard library and `fcntl`, so it targets macOS/Linux. Git is used when available to identify linked worktrees; non-Git directories and missing Git executables fall back to the configured root. It enforces document integrity; it does not replace build, test, API, UI, or external acceptance.

## Required setup

Use `examples/reqflow.yml` and the three files in `templates/`. The CLI requires all three paths:

```yaml
requirements:
  active: docs/requirements-pool.md
  completed: docs/requirements-pool-completed.md
  pending_cancelled: docs/requirements-pool-pending-cancelled.md
  coordinator: main
```

The coordinator must exist in `sessions.worktrees`. Copy `scripts/reqflow.py` into the adopting project's `scripts/` directory. Preserve existing project files and configuration during upgrades.

The supplied templates use Chinese status names and exact section markers. Keep the five-column tables (`ID`, request date, summary, status, attachments) and required headings unchanged. Each cancelled/suspended table heading must appear before its corresponding detail heading; the two status groups may otherwise appear in either order. Table cells cannot contain newlines or any `|` character. Detail files may use `{{REQ_ID}}` as the registration placeholder. If detail content already has a `###`/`####` heading, it must contain the target ID or that placeholder; content without such a heading receives an ID heading automatically.

## Commands

```bash
python3 scripts/reqflow.py check
python3 scripts/reqflow.py register --summary "需求摘要" --status 待梳理 \
  --date 2026-12-02 --attachment "—" --detail-file /path/to/detail.md
python3 scripts/reqflow.py update-status REQ-001 --status 已暂缓 \
  --summary "可选的新摘要" --attachment "可选附件" --detail-file /path/to/replacement.md
python3 scripts/reqflow.py complete REQ-001 --detail-file /path/to/completion.md \
  --summary "可选的完成摘要" --attachment "验收证据" --completed-date 2026-12-02
```

`check` is read-only and may run in any worktree. `register`, `update-status`, and `complete` require the current working directory to be the configured coordinator worktree root. In Git repositories, configured worktree paths resolve from the primary worktree found through `git rev-parse --git-common-dir`, preventing a linked worktree with the same committed configuration from impersonating the coordinator.

Supported states are `待梳理`, `已确认`, `进行中`, `开发完成`, `待外部验收`, `已完成`, `已暂缓`, and `已取消`. Registration and status updates cannot directly create `已完成`; use `complete` after acceptance. Cancelled/suspended requirements must be restored before completion.

## Integrity guarantees

- Writes serialize through `tmp/reqflow.lock` using `fcntl.flock`.
- ID allocation, prevalidation, document transformation, post-validation, and replacement share one lock. There is no standalone `next-id` operation.
- All three documents are validated for duplicate IDs, orphaned or duplicate details, missing sections, stale completed details, and state/section ownership.
- Each file is replaced through a same-directory temporary file and `os.replace`. If a replacement fails, original contents are restored.
- Dates default to the local ISO date; registration detail placeholders resolve only after the locked ID allocation.
- `update-status` deliberately tolerates legacy table/detail placement errors so old entries can be migrated individually. A full `check` remains strict and may keep failing until all legacy entries are repaired.

Run `PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_reqflow.py -v` when the CLI and tests are colocated in `scripts/`, or `PYTHONDONTWRITEBYTECODE=1 python3 tests/test_reqflow.py -v` in this repository. Tests use temporary directories and must not target real requirement documents.

The agent remains responsible for checking actual capabilities before registration, obtaining user decisions, and verifying acceptance before invoking `complete`.
