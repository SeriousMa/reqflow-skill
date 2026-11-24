# Requirement workflow

Use the states, document format, and acceptance vocabulary defined by the project. The common sequence is: triage → confirmed → in progress → development complete → external acceptance when applicable → completed.

## Register

1. Read both active and completed pools. Search by purpose, affected surface, and related requirement IDs, not only exact wording.
2. Merge duplicates or supplements into the existing entry. If IDs already conflict, stop and report instead of renumbering unrelated history.
3. High-risk work involving shared contracts, permissions, money, evidence, data, migrations, or external services needs explicit scope, exclusions, observable acceptance criteria, invariants, and verification methods before implementation.
4. Only the session named by `requirements.coordinator` assigns the next ID. Without `sessions`, the current single session is the coordinator. Re-read both documents immediately before writing because another registration may have completed meanwhile.
5. Use the project's default initial state. Obtain the current date from the environment.

A non-coordinator session returns this draft instead of writing the pools: purpose, scope, exclusions, acceptance criteria, risks, related IDs, and suggested initial state.

## Start

1. Confirm the entry meets its risk-appropriate admission criteria. Do not expand scope while implementing.
2. Bind the worktree to a configured session using the multi-session reference when sessions are enabled.
3. Record the requirement as in progress through the configured coordination session.
4. Keep implementation agents read-only with respect to requirement pools. Integrate and review through the coordinator.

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
- Re-read both pools, add the completed record, and remove the corresponding active entry and obsolete active-only progress text as one coordinated edit.
- Do not commit, merge, push, create a public repository, or publish a release unless the user explicitly requests that action.

If any gate fails, leave the entry in the active pool with its truthful state.
