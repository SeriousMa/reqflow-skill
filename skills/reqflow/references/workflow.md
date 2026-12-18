# Requirement workflow

Use the states, document format, and acceptance vocabulary defined by the project. The common sequence is: triage → confirmed → in progress → development complete → external acceptance when applicable → completed. Cancelled and suspended requirements retain history outside the active pool when `pending_cancelled` is configured.

Structural `check` uses the configured CLI when available. In prompt-only mode, the coordinator re-reads every configured pool after writing and checks duplicate IDs, orphaned or duplicate details, required sections, and state/document ownership before reporting success.

## Register

1. Read the root and relevant module instructions. Check existing requirements, current designs, and actual behavior before deciding that something is new.
   - Fully supported: explain the existing entry point, usage, and limits; do not register a duplicate.
   - Partially supported: identify what already works and register only the missing capability with related IDs.
   - Not supported: continue normal intake.
   - Uncertain: use the project's triage state and record the exact verification gap instead of guessing.
2. Read every configured pool: active, completed, and optional pending/cancelled. Search by purpose, affected surface, and related IDs, not only exact wording.
3. Present necessary optimization advice before registration: reuse opportunities, interaction or business-language alternatives, impacts, rough cost and risk, and whether to merge, split, suspend, or reprioritize. Do not expand scope on your own; only user-adopted conclusions enter the requirement.
4. Merge duplicates or supplements into the existing entry. If IDs already conflict, stop and report instead of renumbering unrelated history.
5. High-risk work involving shared contracts, permissions, money, evidence, data, migrations, or external services needs explicit scope, exclusions, observable acceptance criteria, invariants, and verification methods before implementation.
6. Only the session named by `requirements.coordinator` assigns the next ID. Without `sessions`, the current single session is the coordinator. When a Reqflow CLI is configured, registration must use it; otherwise re-read all documents immediately before the coordinator writes.
7. Use the project's default initial state and obtain the current date from the environment. Name attachments only after registration succeeds and the real ID is known. Run the configured structural `check` after writing.

A non-coordinator session returns a draft instead of writing pools: capability findings and evidence, purpose, scope, exclusions, acceptance criteria, risks, related IDs, optimization suggestions, and suggested initial state.

## Start

1. Confirm the entry meets its risk-appropriate admission criteria. Do not expand scope while implementing.
2. Read each affected module's instructions in addition to the root instructions.
3. Assess the environment using the multi-session reference and present the five-part recommendation before binding or creating anything. This assessment is read-only and applies with or without configured `sessions`.
4. Apply the environment gate before any environment or pool write:
   - If the target worktree already has its configured session binding, verify that binding and its resources read-only and continue without rebinding confirmation. When `sessions` is omitted and no independent session is required, perform the applicable read-only checks without a session binding or command.
   - If worktree creation or a new/changed binding is needed, present the exact target worktree path, branch/base for creation, session, and binding changes. Wait for confirmation unless the user already requested those exact operations up front. After confirmation, perform only the confirmed creation and any binding required when sessions are enabled through the project-defined mechanism; never rebind the current worktree as a substitute or guess a binding subcommand.
   - If confirmation, evidence, configuration, resources, or a safety check is unresolved, stop `start` here. Read-only inspection may continue, but do not write the environment or record the requirement as in progress.
5. After the environment gate passes, record the requirement as in progress through the configured coordination session, using the CLI when configured.
6. Keep implementation agents read-only with respect to requirement pools. Integrate and review through the coordinator.

## Cancel, suspend, and resume

- Record cancellation or suspension only after the user's decision. Preserve the original ID, request date, summary, attachments, details, and reason.
- With the CLI, use `update-status`; it moves the table row and details between the active and pending/cancelled documents. Direct transition to completed is forbidden.
- A cancelled or suspended requirement cannot be completed directly. Restore it to an active state first, then reconfirm its scope and acceptance criteria.
- Run structural `check` after every transition. Never delete history to make a pool look clean.

## Verify

1. Derive checks from the requirement and the project's standard commands. Cover every changed module and shared boundary.
2. Exercise the original scenario end to end with real calls and observable side effects where required. Imports, compilation, screenshots without the required states, or agent reports alone are not acceptance.
3. Record exact commands, outcomes, evidence links, and remaining external dependencies. Do not expose secrets or sensitive business data.
4. If checks fail, keep the requirement active and report the blocker. Do not reduce the agreed acceptance criteria to make it pass.

## Complete

The configured coordination session performs this gate:

- All applicable local implementation and acceptance checks pass.
- Every applicable external acceptance check also passes. If applicable external acceptance is outstanding, keep the requirement in the active pool with the external-acceptance state; do not archive it.
- Missing local evidence is not an external dependency. An external item can be treated as not applicable only when the project already defines that boundary or the user explicitly confirms it; record the reason.
- Original ID, request date, summary, attachments, design and acceptance links, completion date, and remaining issues are preserved.
- Record a real implementation commit when one exists. Otherwise state the branch, worktree, and uncommitted status explicitly.
- With the CLI, use `complete` and a non-empty completion detail file. Without it, re-read every pool and perform one coordinated edit that adds the completed record and removes the active entry plus obsolete active-only progress text.
- Run structural `check` after archiving.
- Do not commit, merge, push, create a public repository, or publish a release unless the user explicitly requests that action.

If any gate fails, leave the entry in its truthful state and pool.
