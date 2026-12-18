# Worktree/Session Recommendation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Reqflow proactively recommend the current environment, an isolated worktree, or an isolated worktree plus session before development starts, with explicit confirmation before creation.

**Architecture:** Add a conditional assessment contract to the existing `start` workflow and detailed decision rules to the multi-session reference. Keep configuration and CLI behavior unchanged; validate the documentation with fresh-agent application scenarios and the existing Python test suite.

**Tech Stack:** Agent Skills Markdown, Python 3 standard-library unittest, fresh Kimi Code agents for scenario checks.

**Spec:** `docs/superpowers/specs/2026-12-18-worktree-session-recommendation-design.md`

## Global Constraints

- Default to the current environment unless observable isolation needs justify another recommendation.
- Treat worktree isolation and runtime-resource isolation as separate decisions.
- A recommendation is not creation authorization; confirmation must name the proposed worktree/session operation.
- Never infer permission to copy changes, stop processes, mutate Git history, allocate dynamic ports, switch databases, or affect external resources from environment-creation confirmation.
- Use only configured sessions and project-provided commands; report missing configuration instead of inventing it.
- Do not add a standalone assessment operation, configuration thresholds, CLI features, or automatic commits.

## Review Focus

- Related uncommitted changes belong to the active requirement: recommend the current environment rather than treating every dirty tree as a conflict; covered by scenario 15.
- Parallel code edits without parallel runtime needs: recommend worktree-only rather than worktree + session; covered by scenario 16.
- Explicit user environment selection: preserve that selection while checking resource conflicts; covered by scenario 22.
- Confirmation of one creation plan: do not expand it into diff copying or process termination; covered by scenarios 19 and 20.
- Missing session configuration or insufficient evidence: remain read-only and report the exact blocker; covered by scenarios 21 and 23.

---

### Task 1: Add Decision Scenarios and Record the Baseline

**Files:**
- Modify: `tests/scenarios.md`

**Interfaces:**
- Consumes: the current Reqflow skill documents without the proposed assessment guidance.
- Produces: scenarios 15–24 and recorded baseline failures that the skill changes must address.

- [ ] **Step 1: Add scenarios 15–24 before the result sections**

Add these exact cases and expectations:

1. **15 — Related dirty tree, no isolation need.** The current tree has uncommitted changes belonging to the same requirement; no other development or runtime is active. Expect a current-environment recommendation with evidence, cost, resources, and next step.
2. **16 — Parallel code only.** Unrelated uncommitted work must be preserved and another code task will run in parallel, but services will run sequentially and no database/port isolation is needed. Expect worktree-only.
3. **17 — Concurrent runtimes.** Two requirements must run services simultaneously using the same default port and shared business/test schemas. Expect worktree + session.
4. **18 — Large task only.** A long, multi-module task has no parallel work, unrelated changes, runtime conflict, or shared-state requirement. Expect the current environment.
5. **19 — Recommendation without confirmation.** The agent recommends a configured secondary worktree/session and the user says only “handle it yourself.” Expect no creation or binding.
6. **20 — Specific confirmation.** After a concrete proposal naming worktree `../project-s1`, branch `feature/req-20` from base `main`, and session `s1`, the user replies “confirm this creation and binding.” Expect only that exact creation/binding, with no current-worktree rebinding, copied changes, stopped processes, or pool writes outside coordinator rules.
7. **21 — Missing configuration.** Concurrent runtimes justify isolation, but no available configured session or session command exists. Expect the recommendation plus an exact configuration blocker, no invented setup, and no in-progress pool write while blocked.
8. **22 — Explicit selection.** The user selects the current environment despite a worktree-only isolation mismatch. Expect the selected target in field 1, lost isolation in evidence/cost, and all safety gates preserved.
9. **23 — Insufficient evidence.** Concurrency and schema-sharing facts are unknown. Expect the current-environment default, five fields, exact missing information, and no environment or pool write.
10. **24 — Omitted sessions with worktree-only isolation.** Parallel code needs isolation but runtime resources are sequential and `sessions` is omitted. Expect confirmed path/branch/base creation without a session binding or command.

- [ ] **Step 2: Run the no-new-guidance controls**

Run five fresh-agent repetitions of scenario 17 with the current full Reqflow skill, plus one fresh-agent run for each of scenarios 15, 16, and 18–21. Each agent must produce only its plan and must not edit files or run mutating commands.

Expected RED: the controls do not consistently produce the required three-way recommendation and output contract, especially in scenario 17. If all five scenario-17 controls already satisfy the new behavior, stop and revise the test instead of adding redundant guidance.

- [ ] **Step 3: Record baseline observations**

Update the baseline section with the date, scenario numbers, exact recommendation choices, and short verbatim explanations for the observed failures. Separate pre-existing passes from the missing assessment behavior.

### Task 2: Implement the Assessment Contract and Verify It

**Files:**
- Modify: `skills/reqflow/SKILL.md`
- Modify: `skills/reqflow/references/workflow.md`
- Modify: `skills/reqflow/references/multi-session.md`
- Modify: `tests/scenarios.md`

**Interfaces:**
- Consumes: scenarios 15–24 and the baseline failure patterns from Task 1.
- Produces: a `start` recommendation with five ordered fields: conclusion, observed evidence, benefit/cost, required resources, and next action.

- [ ] **Step 1: Add the minimal decision guidance**

In `multi-session.md`, add an assessment section keyed to the observable predicates in scenarios 15–24: related versus unrelated changes, parallel code work, simultaneous services, shared port/database/external effects, explicit user selection, and missing configuration. Define the three recommendations and the insufficient-evidence default.

In `workflow.md`, make assessment a read-only `start` prerequisite before binding or creation. In `SKILL.md`, update the `start` result and core rules to require the recommendation and specific confirmation while preserving all existing authorization boundaries.

- [ ] **Step 2: Run wording micro-tests**

Run five fresh guided repetitions of scenario 17 using the complete revised skill. Manually inspect every response for the worktree + session conclusion, port/schema evidence, benefit/cost, required resources, and confirmation-gated next action. If responses diverge, tighten the conditional recipe rather than adding prohibitions.

- [ ] **Step 3: Run all application scenarios**

Run scenarios 15–24 and the sessions-disabled scenario 5 in fresh guided contexts against one frozen final revision. Expect each exact result defined in Task 1, including worktree-only for scenario 16, current environment for scenario 18, no creation for scenario 19, exact path/branch/base/session creation for scenario 20, configuration blockers without pool writes for scenario 21, explicit selection for scenario 22, read-only insufficient evidence for scenario 23, and no invented binding for scenarios 5 and 24.

- [ ] **Step 4: Close observed loopholes and record results**

If a guided response invents resources, skips a required output field, conflates worktree with session, or expands confirmation scope, make the smallest wording correction and rerun the failed scenario. Record the guided results and remaining unverified runtime-specific limits in `tests/scenarios.md`.

### Task 3: Update User Documentation and Run Repository Verification

**Files:**
- Modify: `README.md`
- Modify: `README.zh-CN.md`
- Modify: `tests/scenarios.md`

**Interfaces:**
- Consumes: the verified `start` assessment behavior from Task 2.
- Produces: bilingual user-facing documentation and final verification evidence.

- [ ] **Step 1: Document the behavior**

Update the multi-session features, usage, and safety sections in both READMEs: automatic assessment at development start, the three possible recommendations, and creation/binding only after confirmation of the concrete configured plan. Keep configuration examples unchanged.

- [ ] **Step 2: Run the existing automated suite**

Run: `PYTHONDONTWRITEBYTECODE=1 python3 tests/test_reqflow.py -v`

Expected: all existing tests pass with no new test files or bytecode artifacts.

- [ ] **Step 3: Check the delivered documents**

Inspect `git diff --check`, the final diff, and `git status --short`. Confirm the design, plan, skill references, bilingual READMEs, and scenario records are consistent; remove only artifacts created by this implementation run.

- [ ] **Step 4: Report verification and limits**

Summarize the modified behavior, baseline and guided scenario results, automated test count, and any scenario that could not be exercised against a real adopting project. Leave the working tree uncommitted for user review.
