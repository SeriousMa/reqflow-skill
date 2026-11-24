---
name: reqflow
description: Use when registering, triaging, developing, verifying, completing, or archiving tracked requirements, or when parallel development sessions need Git worktree, port, or database isolation.
---

# Reqflow

## Overview

Coordinate requirement delivery without confusing implementation with acceptance. Keep project-specific paths and commands in `.reqflow.yml`; never invent them.

## Start here

1. Read the project's instructions and `.reqflow.yml` from the repository root.
2. Identify the requested operation: `register`, `start`, `verify`, `complete`, or `doctor`. Perform only the requested phases.
3. If configuration or acceptance criteria needed for a write are missing, stop and report the exact gap. Read-only inspection may continue.
4. Follow [references/workflow.md](references/workflow.md) for requirement operations or [references/multi-session.md](references/multi-session.md) for environment operations.

## Quick reference

| Operation | Required result |
|---|---|
| `register` | Deduplicated entry, coordinator-assigned ID, explicit initial state |
| `start` | Confirmed scope; explicit worktree/session binding when sessions are enabled |
| `verify` | Requirement-specific build, test, and real behavioral evidence |
| `complete` | Preserved history and evidence; coordinated removal from active pool |
| `doctor` | Read-only report of configuration, worktree, session, ports, and blockers |

## Core rules

- The session named by `requirements.coordinator` exclusively assigns IDs and writes requirement pools. Other sessions submit drafts and verification reports. Without `sessions`, the current single session is the coordinator.
- Re-read both requirement documents before assigning an ID or archiving. Stop on duplicate IDs or conflicting concurrent edits; never silently repair unrelated entries.
- `Development complete` is not `Completed`. Archive only after every applicable acceptance check passes. Keep requirements with outstanding applicable external acceptance in the active pool.
- Never create worktrees, copy uncommitted changes, stop processes, mutate Git history, publish, or alter external resources on vague authorization such as “handle it yourself.”
- Use configured session commands and fixed resources. Do not guess bindings, allocate dynamic ports, select another database, or weaken test guards.

## Common rationalizations

| Excuse | Reality |
|---|---|
| “Only copy the needed source files.” | That still copies uncommitted work and needs explicit authorization. |
| “The user did not care whether other sessions stop.” | Indifference is not permission to terminate a process. |
| “Merge will resolve document conflicts later.” | Merge cannot make duplicate IDs unique or prove acceptance. |
| “Type checking and builds passed.” | They do not replace required real API, UI, permission, or side-effect verification. |
| “The report can be written after archiving.” | Missing evidence means the completion gate is not satisfied. |

## Red flags

Stop and reassess when you hear: “archive now and verify later,” “copy the diff anyway,” “kill whatever owns the port,” “pick any free session,” or “let sessions assign their own IDs.”

## Common mistakes

- Treating the skill as an executor: project scripts enforce isolation; the skill coordinates judgment and checks.
- Requiring every phase for a narrow request: honor the requested phase and its gates.
- Recording an invented commit: if work is uncommitted, record its branch, worktree, and uncommitted state instead.
