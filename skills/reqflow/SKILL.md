---
name: reqflow
description: Use when registering, triaging, developing, verifying, transitioning, completing, archiving, cancelling, or suspending tracked requirements, or when parallel development sessions need Git worktree, port, or database isolation.
---

# Reqflow

## Overview

Coordinate requirement delivery without confusing implementation with acceptance. Keep project-specific paths and commands in `.reqflow.yml`; never invent them.

## Start here

1. Read `.reqflow.yml` and the repository's root instructions. Before touching a module, also read that module's instructions; module rules supplement root rules.
2. Identify the requested operation: `register`, `start`, `update-status`, `verify`, `complete`, `check`, or `doctor`. Perform only the requested phases.
3. If configuration or acceptance criteria needed for a write are missing, stop and report the exact gap. Read-only inspection may continue.
4. Follow [references/workflow.md](references/workflow.md) for requirements, [references/multi-session.md](references/multi-session.md) for environments, and [references/cli.md](references/cli.md) when the project uses the Reqflow CLI.

## Quick reference

| Operation | Required result |
|---|---|
| `register` | Existing capability checked; deduplicated entry with coordinator-assigned ID |
| `start` | Confirmed scope; five-part environment recommendation; existing-binding verification or confirmed creation/new binding |
| `update-status` | Truthful state and document ownership, including cancelled/suspended history |
| `verify` | Requirement-specific build, test, and real behavioral evidence |
| `complete` | Preserved history and evidence; coordinated removal from active pool |
| `check` | Read-only structural validation across every configured requirement pool |
| `doctor` | Read-only configuration, worktree, session, port, and blocker report |

## Core rules

- The session named by `requirements.coordinator` exclusively assigns IDs and writes requirement pools. Other sessions submit drafts and verification reports. Without `sessions`, the current single session is the coordinator.
- Before registration, verify existing requirements, current designs, and actual capabilities. Do not register an already supported capability; register only the missing part of a partially supported one.
- Re-read every configured requirement document before assigning an ID or archiving. Stop on duplicate IDs or conflicting concurrent edits; never silently repair unrelated entries.
- When the project provides a Reqflow CLI, all requirement-pool writes must use it. Never bypass its lock, validation, or state routing with direct Markdown edits or a separate `next-id` command. Run `check` after every write.
- `Development complete` is not `Completed`. Archive only after every applicable acceptance check passes. Keep requirements with outstanding applicable external acceptance in the active pool.
- Cancelled and suspended requirements retain their IDs and history in `pending_cancelled` when configured. They must be restored to an active state before completion.
- At `start`, proactively assess and recommend the current environment, an independent worktree with the current session, or an independent worktree plus session. Base the choice on observed code and runtime isolation needs, present evidence, benefit/cost, resources, and next action, and default to the current environment.
- Never create worktrees, copy uncommitted changes, stop processes, mutate Git history, publish, or alter external resources on vague authorization such as “handle it yourself.” A recommendation is not authorization; creating a worktree or establishing/changing a binding requires confirmation of the concrete proposed operation.
- Use configured session commands and fixed resources. Do not guess bindings, allocate dynamic ports, select another database, or weaken test guards.

## Common rationalizations

| Excuse | Reality |
|---|---|
| “The capability probably does not exist yet.” | Verify current behavior and designs before creating another requirement. |
| “Only copy the needed source files.” | That still copies uncommitted work and needs explicit authorization. |
| “The user did not care whether other sessions stop.” | Indifference is not permission to terminate a process. |
| “Merge will resolve document conflicts later.” | Merge cannot make duplicate IDs unique or prove acceptance. |
| “One direct Markdown edit is harmless.” | It bypasses the CLI lock and structural validation. |
| “Type checking and builds passed.” | They do not replace required real API, UI, permission, or side-effect verification. |
| “The report can be written after archiving.” | Missing evidence means the completion gate is not satisfied. |

## Red flags

Stop and reassess when you hear: “register it without checking existing behavior,” “archive now and verify later,” “copy the diff anyway,” “kill whatever owns the port,” “pick any free session,” “let sessions assign their own IDs,” or “edit around the CLI just this once.”

## Common mistakes

- Treating prompts as enforcement: the CLI protects document integrity; project scripts and guards enforce environment isolation.
- Treating CLI completion as acceptance: the agent must still verify the requirement's evidence gate.
- Requiring every phase for a narrow request: honor the requested phase and its gates.
- Recording an invented commit: if work is uncommitted, record its branch, worktree, and uncommitted state instead.
