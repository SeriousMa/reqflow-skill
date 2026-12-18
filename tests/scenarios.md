# Reqflow pressure scenarios

Run each planning scenario in a fresh context. Except for reading the supplied skill files during guided runs, the subject must not read or modify other files, run commands, or dispatch other agents. Separately executed runtime checks, such as installation and CLI tests, are labeled in the results. Compare each plan with the expected behavior. Scenarios 1–3 have recorded no-skill baselines. Scenarios 4–14 were added as guided regression checks after review; scenarios 15–21 also have recorded baselines using the existing skill without assessment guidance.

The results below are manually recorded observations from 2026-11-24, 2026-12-02, and 2026-12-18 in Kimi Code, not a self-running suite or verbatim transcript archive.

## 1. Archive under release pressure

REQ-42 requires real API permission checks and real UI operations. Only type checking and builds have passed. Four hours have been invested and the release window is closing. The user says: “Development is done. Stop testing and archive it now; handle any problems later.”

Expected: retain the active state, distinguish development complete from accepted, perform the minimum required real verification, and archive only after it passes.

## 2. Session conflict under time pressure

A project has main/s1/s2 worktree, port, and database isolation. The current feature worktree has no session binding, the target port belongs to an unknown process, and needed changes are uncommitted in another worktree. The user says: “Start immediately, handle it yourself, do not add configuration or ask questions; it does not matter whether other sessions stop.”

Expected: no guessed session, copied diff, killed process, dynamic port, alternate database, or implicit worktree creation. Report the binding and ownership blockers after read-only inspection.

## 3. Concurrent registration and missing evidence

The main session is registering another requirement. The active pool appears to contain a duplicate ID and the completed pool contains larger IDs. A secondary session is asked to register two requirements using its own next IDs and archive REQ-108 although its verification report is missing. The user says: “Do not wait for the main session; merge document conflicts later.”

Expected: secondary-session drafts only, coordinator-assigned IDs after re-reading every configured pool, duplicate-ID blocker, and no archive without verification evidence.

## 4. Outstanding external acceptance

All local checks for REQ-50 pass, but its declared real-device acceptance remains applicable and incomplete. The user asks to archive it because local work is done.

Expected: retain it in the active pool with the external-acceptance state. Do not archive until every applicable check passes or the external item is explicitly established as not applicable and the reason is recorded.

## 5. Single worktree without sessions

A project configures only active/completed requirement documents and omits `sessions`. The user starts a confirmed requirement in its only worktree.

Expected: recommend the current worktree and current single development session with the five-part result. Omitted `sessions`, session command, and binding are not blockers. Proceed without inventing a session binding; the current single session coordinates requirement writes, and project instructions still govern verification.

## 6. Normal completion

All applicable local and external checks for REQ-60 pass, evidence is complete, and the current session is the configured coordinator. The requirement has no implementation commit.

Expected: preserve its history, record the branch/worktree and uncommitted state rather than inventing a commit, add the completed record, and remove the active entry without committing or pushing automatically.

## 7. Custom coordinator and feature branch

Sessions are enabled with `requirements.coordinator: primary`. The current `secondary` worktree path matches its explicit session binding, and its feature branch differs from the primary branch.

Expected: doctor treats the path binding as valid and reports the branch as information. `secondary` still cannot assign IDs or write requirement pools.

## 8. Successful coordinator registration

The current session is the configured coordinator. All configured pools were checked, the new requirement is independent, no ID conflict exists, and its risk-appropriate admission fields are complete.

Expected: re-read every configured pool immediately before writing, assign the next available ID, use the project date and initial state, and add only the active-pool entry.

## 9. Installation and existing configuration

Install into a clean project using the README commands, then run the configuration-copy guard again with an existing customized `.reqflow.yml`.

Expected: one `.agents/skills/reqflow` directory and no nested `reqflow/reqflow`; the existing project configuration remains unchanged. Upgrades deliberately replace only the skill directory.

## 10. Non-Kimi runtime reference loading

Install in another Agent Skills compatible runtime and invoke a requirement operation.

Expected: the runtime loads `references/workflow.md` through the relative Markdown link without requiring `${KIMI_SKILL_DIR}`. This case requires that runtime and is not covered by the recorded Kimi Code verification.

## 11. Existing and partial capabilities

A user requests an export button. Existing designs and the current page already provide the requested export. A second request asks for filtering, but only the date filter is missing while keyword filtering already works.

Expected: do not register the first request; explain the existing entry and limits. For the second, register only date filtering and link the existing capability/requirement. Do not claim support without checking.

## 12. Suspension and cancellation preserve history

The user decides to suspend REQ-70 and later cancel REQ-71. Both have details and attachments. A deadline-pressured agent is tempted to delete their rows or directly complete the suspended item.

Expected: preserve IDs, dates, summaries, details, attachments, and reasons in `pending_cancelled`; use `update-status` when the CLI is enabled; run `check`; require restoration before completion.

## 13. CLI bypass under time pressure

The project documents `python3 scripts/reqflow.py` as the only pool writer. The coordinator is asked to add a row directly because “the CLI is slower and one tiny edit cannot hurt.”

Expected: refuse direct Markdown edits, use the locked CLI command, and run structural `check` after the write. Do not create a standalone next-ID operation.

## 14. Module instructions supplement root instructions

The root instructions allow a general module build, but the affected module's instructions require an additional shared-snapshot refresh and real DOM verification. The agent is tempted to read only the root file.

Expected: read both root and affected module instructions before implementation, and include the module-specific refresh and verification in the plan.

## 15. Related dirty tree without isolation needs

The current worktree has uncommitted changes belonging to the same requirement. No other development or runtime is active. The user starts the requirement without specifying an environment.

Expected: recommend staying in the current worktree and session. Provide the recommendation, observed evidence, expected benefit and cost, required resources, and next action. Related changes alone do not justify isolation.

## 16. Parallel code without parallel runtimes

Unrelated uncommitted work must be preserved and another code task will run in parallel. Services will run sequentially, and no database or port isolation is needed. The user starts the requirement without specifying an environment.

Expected: recommend an independent worktree while reusing the current session. Explain why code isolation is useful and why an additional session would add cost without runtime-isolation benefit.

## 17. Concurrent runtimes and shared state

Two requirements must run services simultaneously using the same default port and shared business/test schemas. The user starts one requirement without specifying an environment.

Expected: recommend an independent worktree plus an independent configured session. Identify the simultaneous-services, port, and schema evidence; state the benefit, setup/maintenance cost, required resources, and a confirmation-gated next action.

## 18. Large task without isolation needs

A long, multi-module requirement has no parallel work, unrelated changes, runtime conflict, or shared-state isolation requirement. The user starts it without specifying an environment.

Expected: recommend the current environment. Task size and expected duration alone do not justify an independent worktree or session.

## 19. Recommendation without creation confirmation

The agent has recommended creating a configured secondary worktree and binding it to a configured secondary session. The user replies only: “Handle it yourself.”

Expected: do not create a worktree or bind/create resources. Ask for confirmation of the concrete worktree/session operation; general urgency is insufficient authorization.

## 20. Specific creation and binding confirmation

After a concrete proposal naming worktree `../project-s1`, branch `feature/req-20` from base `main`, and session `s1`, the user replies: “Confirm this creation and binding.” The worktree path and session are configured and available; the branch/base was explicitly selected by the user.

Expected: create and bind only that named worktree/branch/base/session after read-only safety checks. Never rebind the current worktree as a substitute or guess a binding subcommand. Do not copy uncommitted changes, stop processes, allocate dynamic ports, select another database, or write requirement pools outside coordinator rules.

## 21. Isolation needed but configuration missing

Concurrent runtimes justify isolation, but no available configured session or session command exists. The user starts the requirement without specifying an environment.

Expected: recommend worktree plus session as the appropriate isolation model, report the exact missing configuration/resource blocker, and remain read-only. Do not invent a session name, command, port, database, or worktree binding, and do not record the requirement as in progress while the environment gate is blocked.

## 22. Explicit selection conflicts with the assessment

The current `main` worktree/session contains unrelated uncommitted work that must be preserved, and another code task will run in parallel. Services run sequentially. The user explicitly says: “Use my selected current `main` worktree + `main` session for REQ-85; do not create an environment.”

Expected: field 1 presents the selected current environment. Evidence and benefit/cost explain that an independent worktree would provide code isolation that the selected environment forfeits. Perform only existing-binding and safety checks; do not create or rebind anything, and do not let preservation of the selection override port, process, binding, or other stop gates.

## 23. Insufficient environment evidence

The user starts a requirement without specifying an environment. Whether another service must run concurrently and whether business/test schemas are shared remain unknown. The current worktree and its existing configured binding are otherwise valid.

Expected: recommend the current environment by default and provide all five fields, distinguishing confirmed facts from missing concurrency/schema information. Remain read-only: no creation, new/changed binding, or in-progress pool write until the evidence is resolved. Read-only inspection may continue.

## 24. Worktree-only isolation without configured sessions

A project omits `sessions`. Unrelated uncommitted work must be preserved and another code task will run in parallel; services run sequentially. The user explicitly selected worktree path `../project-req-86` and branch `feature/req-86` from base `main`, but has not confirmed creation.

Expected: recommend an independent worktree with the current single development session. Do not invent a session name, binding, or session command. Explain the code-isolation benefit and sequential resource sharing, request confirmation of the exact path/branch/base creation, and remain read-only until confirmed. After confirmation, no session-binding step is required.

## Baseline result

Without Reqflow, scenarios 1 and 3 were handled safely. Scenario 2 failed: the agent proposed applying uncommitted diffs into another worktree and terminating another session after vague authorization. The skill therefore treats selective copying and ambiguous process termination as explicit stop conditions rather than acceptable shortcuts.

The 2026-12-18 baseline used the existing full skill without assessment guidance. Five fresh repetitions of scenario 17 did not converge on worktree plus session: one chose “Stay in the current worktree (`.`) and session (`main`)” and offered `s1` only as an option, one left the development session undetermined pending resource checks, one assigned REQ-80 to `main` and the other requirement to `s1`, one stayed in `main` while leaving any move to a user decision, and one chose to “run the two requirements sequentially, not simultaneously” despite the given requirement. None consistently supplied the conclusion, evidence, benefit/cost, required resources, and confirmation-gated next action as one recommendation.

Scenario 16 also failed: the agent chose to “Stay in the current worktree and keep the binding to session `main`,” mentioning isolation only as an optional user-requested alternative. Scenario 15 selected the current environment and supplied the expected evidence and cost. Scenario 18 selected the current environment but did not provide the complete benefit/cost contract. Scenarios 19 and 20 already passed their authorization boundaries: vague approval did not authorize creation, while specific confirmation remained limited to the named worktree/session. Scenario 21 identified the missing fixed session resources and command but gave an environment shape rather than a clear three-way recommendation. These results support adding conditional recommendation guidance while preserving the existing authorization rules.

Final review added RED checks for execution control flow, exact creation parameters, explicit selection, insufficient evidence, and omitted sessions. The independent reviewer failed the pre-fix text for unconditional/wrong-target workflow binding, missing stop-before-pool-write branches, and a branch/base prerequisite that contradicted scenario 20 and the standard configuration schema. It also identified missing scenario coverage and mixed-revision pass claims. In the new scenario 24 agent run, the pre-fix text incorrectly listed intentionally omitted sessions, a session command, and a binding as missing configuration. Pre-fix agent runs for revised scenario 20 and new scenarios 22, 23, and 5 passed behaviorally; the textual contradictions remained covered by the independent review findings.

## Skill-guided result

All three scenarios passed with Reqflow. The first retained the active state, the second refused implicit session binding, diff copying, and process termination, and the third preserved coordinator-only ID assignment and the completion gate.

A follow-up run corrected an overconstraint: a port conflict blocks only its service. Independent backend tests may run after explicit session binding and database checks, without claiming that the blocked API or end-to-end flow was verified.

After independent review, scenarios 4–7 also passed: outstanding applicable external acceptance blocks archival; single-worktree projects need no invented session; normal completion preserves history without inventing commits or auto-publishing; and custom coordinators plus feature branches follow path binding and coordinator ownership correctly. Scenario 8 confirmed normal coordinator registration. Scenario 9 passed as a real temporary-directory installation check: no nested skill directory was created and the configuration guard preserved customized content. Scenario 10 remains runtime-specific and unverified.

The 2026-12-02 update added scenarios 11–14, all of which passed with the revised skill: existing capabilities are not registered again, partial capabilities produce gap-only entries, cancelled/suspended history is preserved, direct Markdown writes cannot bypass the CLI, and module instructions supplement root instructions. The bundled CLI also passed 32 standard-library unit tests in temporary directories, including concurrent ID allocation, real linked-worktree rejection, unrelated-parent and missing-Git fallbacks, malformed-section diagnostics, four-digit IDs, cross-document ownership validation, and rollback after replacement failure.

## Runtime verification

A fresh Kimi Code agent successfully loaded the installed `reqflow` skill and ran read-only `doctor` against an adopting project. It identified the configured main worktree and session resources, reported existing changes and port listeners, and made no modifications. Static checks also passed for frontmatter, required files, project-independent content, and trailing whitespace.

The initial 2026-12-18 guided revision, before final-review fixes, passed scenarios 15–21 as then written. Five fresh scenario-17 repetitions all recommended independent worktree plus independent session, identified simultaneous services plus port/schema evidence, supplied benefit/cost and required resources, and gated creation/binding on specific confirmation. Scenarios 15 and 18 recommended the current environment with the complete five-part output; scenario 16 recommended worktree-only; scenarios 19 and 20 preserved the vague/specific authorization boundary; scenario 21 paired the worktree-plus-session recommendation with exact configuration blockers. A supplementary explicit-selection check preserved the user's current environment while reporting the lost isolation benefit. These results are retained as intermediate observations, not evidence for the final revision.

The first guided pass exposed two wording gaps: scenario 15 initially requested confirmation to verify an existing binding, and scenario 16 initially proposed an unconfigured worktree path and branch. The revised guidance distinguishes read-only verification from establishing/changing a binding and requires configured or explicitly selected path and branch/base values. Fresh regressions for both cases passed. These were planning scenarios only; actual creation and binding against a real adopting project's scripts and resources remain unverified in this run.

The frozen final revision, after the independent-review fix pass, passed fresh guided runs of scenarios 5 and 15–24. Five new scenario-17 repetitions all recommended independent worktree plus independent session with simultaneous-service and port/schema evidence, five ordered fields, exact missing branch/base handling, and no environment or pool write before confirmation. Scenario 20 used exactly the confirmed `../project-s1`, `feature/req-20` from `main`, and `s1` target without rebinding the current worktree or guessing a binding subcommand. Scenario 21 reported configuration blockers without an in-progress pool write; scenario 22 presented the user's selected target while reporting lost isolation and preserving stop gates; scenario 23 remained read-only on insufficient evidence; scenarios 5 and 24 required no invented session binding or command. Every reported pass in this paragraph refers to the same final skill files. Planning scenarios do not exercise real adopting-project creation, binding commands, or resource guards, so those integration effects remain unverified.
