---
name: manage-trunk-based-development
description: Manage trunk-based development with small, frequent integrations into one releasable trunk, short-lived change branches, feature flags, release from trunk, and optional release branches with trunk-first bug fixes. Use when working in a trunk-based repository, choosing between trunk-based development and Gitflow, preparing a release or backport, managing feature flags, or reviewing branch and release policies.
---

# Manage Trunk-Based Development

Integrate small changes into one shared trunk frequently and keep that trunk
releasable. Use short-lived branches for review when policy requires them, hide
incomplete work behind flags or branch by abstraction, and cut release branches
only when a release model needs them. Adapt names and mechanics to existing
policy; do not impose a new workflow silently.

## Decide Whether Trunk-Based Development Fits

Trunk-based development (TBD) is a core practice for continuous integration and
delivery: a single trunk stays green and ready to deploy while changes land in
small batches. Atlassian recommends merging open, merge-ready branches at least
daily and using short-lived branches with few commits. The Trunk Based
Development site emphasizes releasing either directly from trunk or from a
just-in-time release branch that is deleted after support ends.

- Prefer TBD for frequent integration and production delivery with small
  batches, fast reliable CI, and a team able to keep trunk green.
- Feature flags and branch by abstraction let unfinished work land safely in
  trunk without exposing it to users or blocking other developers.
- Release branches are an optional exception, not a second long-lived
  development branch. Use them only when release timing, version support, or
  hardening requires a snapshot; continuous-delivery teams release from trunk.
- Consider Gitflow or another scheduled-release model only when the team
  already uses it or explicitly needs long-lived stabilization and version
  branches. Do not migrate topology as a side effect of an ordinary change.
- Multiple supported production versions need an explicit backport and
  end-of-support policy; TBD defines the trunk, not a version-support matrix.
- GitHub Flow — one long-lived `main`, short-lived feature branches, PR review,
  and CI/CD deployment after merge — is a close practical variant of PR-based
  TBD. What matters is not whether PRs exist, but whether branches stay short-
  lived, batches stay small, trunk stays releasable, and releases come from
  trunk or an explicit release mechanism.
- TBD depends on discipline and quality gates, not the absence of review.
  Direct-to-trunk commits are safe only where tests, linting, security checks,
  and review culture genuinely catch mistakes. Less experienced teams or weak
  automation need stronger review, smaller changes, and enforced CI first, not
  a shortcut around verification.
- Toptal's comparison frames Gitflow as stronger for open-source projects with
  untrusted contributors, junior-heavy teams, or large established products
  needing strict control. Treat that as a risk trade-off, not a rule: protected
  trunk, CODEOWNERS, required review, merge queues, and feature flags can provide
  strict control in TBD as well.

## Inspect Before Acting

Read repository instructions, contribution guidance, CI configuration, merge
queue and release automation, branch protections, feature-flag conventions, and
recent pull requests where accessible. Establish the trunk branch, production
release source, supported release branches or tags, remote, version/tag
convention, merge strategy, required checks, and rollback/flag controls.

Start with read-only inspection:

```bash
git status --short --branch
git diff
git diff --cached
git branch -avv
git worktree list --porcelain
git remote -v
git log --graph --decorate --oneline -30
git tag --list
```

Remote-tracking refs may be stale. Fetch the intended remote when permitted, then
compare local and remote tips before choosing a base. Never assume the remote is
named `origin`, the trunk is named `main`, or the trunk tip is the deployed
production revision. If production is not shipped from trunk, confirm the
affected release tag or branch and whether a supported-version branch exists.

Preserve unrelated work and existing staging. Do not auto-stash, discard changes,
or switch branches over in-progress work. Use an agreed isolated worktree or ask
when local changes conflict with the operation. Stop if a merge, rebase,
cherry-pick, or revert is already in progress and its ownership is unclear.

## Branch and Release Contract

Names below are conventions, not requirements. Map `trunk` to the repository's
primary branch (`main`, `master`, or similar). Git relies on lightweight refs,
so the discipline lives in lifetime, ownership, and release rules, not branch
names alone.

| Ref | Base | Purpose | Required destinations |
| --- | --- | --- | --- |
| `trunk` (`main`/`master`) | Existing primary history | Always-releasable integration line; source of fixes and releases | Receives approved small changes; release tags identify released commits |
| `change/<name>` (short-lived) | Current verified trunk tip | One small change for review, CI, or isolation; at most one developer, pair, or one developer plus their agents | Integrated into trunk through the approved path, then deleted |
| `release/<version>` (optional, short-lived) | Chosen tested trunk commit, which may be behind trunk HEAD | Release stabilization, version metadata, documentation, and backported fixes; no ongoing feature development | Release tag on the tested commit; receives selected fixes via cherry-pick from trunk; deleted after release support ends |
| `fix/<name>` (short-lived) | Verified trunk tip normally; affected production tag/branch only when the bug cannot be reproduced on trunk | Minimal production repair | Trunk first, then cherry-picked to affected release branch/tag when needed; branch-first fixes must be backported immediately |

Short-lived change branches should live for hours to a couple of days, including
time spent waiting for review. Keep one small scoped change per branch; split a
larger feature into multiple trunk integrations. A short-lived branch belongs to
one developer, pair, or one developer and their agents — not multiple developers
using it as a shared integration branch. Merging a branch into another feature
branch or directly into a release branch breaks the TBD contract.

## Execute the Appropriate Lifecycle

### Initialize Only When Requested

Confirm adoption, trunk name, protections, CI, and release policy first. If a
repository has no primary branch or a prototype needs initialization, create
the trunk explicitly from the intended baseline, not arbitrary `HEAD`. Creating
a branch does not create history. Publishing the branch, configuring protections,
and enabling CI or merge queues are separate authorized operations.

Plain Git is sufficient; no workflow extension is required. Do not delete a
long-lived `develop` branch or rewire CI/release automation during an ordinary
feature task. Treat a migration to TBD as its own explicitly scoped change.

### Small Change (Short-Lived Branch or Direct to Trunk)

1. Inspect the repository and sync from the verified current remote trunk tip.
   Follow repository policy: protected trunk or required review means use a
   short-lived branch/PR, not a direct push.
2. Create one short-lived branch from the verified trunk tip when needed, or
   work directly on trunk only where the repository permits it. Keep the change
   small, focused, and attributable to one developer/pair and their agents.
3. Implement and verify before landing: run the relevant tests, build, lint,
   type checks, and any required migration or behavior checks. For incomplete
   user-facing behavior, keep it behind an inactive flag and test both states.
4. If the branch lives beyond a day, re-sync from trunk and rerun affected
   checks. Do not merge the branch into another in-progress branch. If the work
   cannot fit a short-lived change, split it or switch to feature-flag/branch-by-
   abstraction slices that can each land safely.
5. Review the full diff against current trunk, not just the latest commit.
   Integrate through the repository's approved review, merge-queue, and CI path.
   Respect the established squash/rebase/merge policy and required approvals.
6. Validate the resulting trunk commit after integration. If trunk breaks,
   prioritize fixing it or reverting the offending commit with `git revert`
   rather than continuing to land unrelated changes.
7. Delete the change branch after confirmed integration and authorized cleanup.
   Start follow-up work from a fresh branch off current trunk; do not keep or
   reuse the old branch as an ongoing development line.

### Feature Flags and Longer Changes

1. When a feature cannot be delivered safely in one short-lived change, land
   incremental slices on trunk behind an inactive feature flag or use branch by
   abstraction. Keep the default state safe and deployable.
2. Give each flag an owner, rollout plan, and removal condition. Test disabled
   and enabled paths; monitor errors when enabling. Do not use flags to bypass
   required compliance, security review, or production approval.
3. Roll features out progressively when supported. A flag can act as a fast
   kill switch without redeploying, but flag state is not a substitute for
   validating code and data migrations.
4. Remove flags and dead paths through normal trunk changes once rollout is
   complete or abandoned. Long-lived flags become hidden branches and technical
   debt; track and expire them.

### Release from Trunk

1. Confirm the exact tested trunk commit, release scope, required checks, and
   version/tag convention. Do not assume the latest commit is the intended
   release; choose and record the verified commit.
2. Run the release verification on that commit. Tag it according to repository
   policy and signing convention; check that the tag does not already exist
   locally or remotely. Never move a published tag. Publishing a tag or
   triggering deployment requires explicit authorization.
3. For high-cadence delivery, fix defects on trunk and roll forward. Use a
   feature-flag disable or `git revert` when a quick rollback is needed, then
   land the corrected change through normal integration.
4. If an older deployed version needs a patch, create a short-lived release
   branch retroactively from its release tag or trusted commit, then apply the
   trunk-first fix described below. Do not branch from unverified trunk HEAD.
5. Verify the resulting release commit and report deployment separately: a local
   merge, tag, or CI pass does not prove production deployment.

### Release Branch (Optional, Lower Cadence or Version Support)

1. Confirm release scope, version, and the chosen trunk commit. Cut
   `release/<version>` just in time from that tested commit; it may be behind
   trunk HEAD or created retroactively from a trusted tag/commit. Prefer
   excluding unfinished behavior with a disabled flag when practical.
2. Freeze feature scope on the release branch. Allow only stabilization fixes,
   release metadata, documentation, and required backports. Continue normal
   development on trunk without slowing for the branch cut.
3. Reproduce and fix production bugs on trunk first, with a regression test, and
   verify the fix on trunk. Then cherry-pick the specific commit(s) to the
   release branch, using an isolated worktree when helpful, and rerun the
   release-branch CI and required QA. Keep an audit trail of what was
   cherry-picked and who approved it.
4. If a defect genuinely cannot be reproduced on trunk, fixing on the release
   branch is an exception: validate it there, then backport the repair to trunk
   immediately and record the risk or deferred propagation. Never treat the
   release branch as the only source of the fix.
5. Tag the tested release commit, integrate it through the required release
   process, and validate the deployed result. A release tag or branch is not a
   deployment record. Keep the release branch only while that version is still
   supported or in production; do not merge the release branch back into trunk.
6. Before deleting a release branch under authorized cleanup, ensure an
   immutable tag exists at the released commit and all supported fixes are in
   trunk or properly backported. Deleting an unsupported release branch must
   not lose the only record of a patch.

### Production Fix and Patch Release

- If production deploys from trunk, fix on trunk through the normal small-change
  path, validate, and deploy or roll forward. Use `git revert` for a bad trunk
  commit when needed.
- If production runs a release branch or tag, fix on trunk first when the defect
  exists there, then cherry-pick the exact fix to the affected release branch or
  a retroactively created branch from the tag. Validate both trunk and the
  release target, tag the patch release, and update the backport record.
- The branch-first exception applies only when trunk reproduction is impossible.
  Backport immediately to trunk and record the follow-up; do not leave a fix
  only on a maintenance branch.
- Never rewrite shared trunk or release history with force-push, and never move
  a published release tag to hide a bad release.

## Integration and Safety Gates

- A request to explain or plan a workflow is not permission to mutate Git
  history. Commit, merge, tag, publish, deploy, and delete only within the
  user's authorized scope. A request to implement a fix alone is not permission
  to release it.
- Respect protected branches, required review, merge queues, and required checks.
  Prefer the repository's PR process over local merges into protected trunk; do
  not bypass failed checks, hooks, or reviews.
- Do not force-push, rebase shared trunk or release history, force-delete
  branches, or move published tags as routine cleanup. Use `git revert` for
  shared history. Use `git branch -d` only after confirming integration; if it
  refuses, inspect why instead of automatically escalating to `-D`.
- For ordinary merges, `git merge-base --is-ancestor <source-tip> <destination>`
  verifies reachability (exit status zero), not correctness. Cherry-picks and
  squash/rebase integrations do not preserve ancestry: verify exact commit IDs,
  patch equivalence (`git cherry -v <destination> <source>`), PR/audit records,
  and rerun tests on the destination.
- Push only approved, explicit branch/tag refs. Avoid broad `--all` or `--tags`
  pushes that could publish unrelated work. Keep local, remote, and deployed
  status distinct, especially if only part of a release or backport succeeds.
- Inspect conflicts file by file. Never resolve an entire integration by
  blindly choosing one side. Recheck version files, changelogs, flags, and
  behavior after resolution.
- A short-lived branch is not a sandbox for unsafe defaults: keep flags off
  until authorized, protect secrets, and do not merge agent-generated changes
  without reviewing the diff and verification evidence.
- When several agents or worktrees run in parallel, each branch still obeys the
  short-life and single-worker rules. Integrate one change at a time, re-sync
  the others, and remove merged or abandoned worktrees promptly.

## Deliverable

Report the chosen lifecycle, verified base commit, trunk and release policy,
branch or ref names, feature-flag state and cleanup owner, checks actually run,
and remaining approvals. For completed operations, include resulting commit/tag
identifiers, local versus published versus deployed status, and any outstanding
backport, release-branch retirement, or flag cleanup. Never claim a release is
complete while a required propagation, tag, flag decision, or verification path
is missing.

## Source

Based on [Atlassian's Trunk-based development guide](https://www.atlassian.com/continuous-delivery/continuous-integration/trunk-based-development)
and the [Trunk Based Development site](https://trunkbaseddevelopment.com/)
(Paul Hammant and contributors), including its pages on
[short-lived feature branches](https://trunkbaseddevelopment.com/short-lived-feature-branches/),
[branch for release](https://trunkbaseddevelopment.com/branch-for-release/), and
[release from trunk](https://trunkbaseddevelopment.com/release-from-trunk/),
accessed 2026-12-24. Also draws on Toptal's
[Trunk-based Development vs. Git Flow](https://www.toptal.com/developers/software/trunk-based-development-git-flow)
by Konrad Gadzinowski (last updated 2026-04-01) for decision trade-offs and the
GitHub Flow comparison. The Toptal article is editorial; its trust/seniority
framing is treated as a risk trade-off rather than a rule, and the operational
branch and release rules follow Atlassian and Trunk Based Development. Adapted
into operational instructions rather than reproduced. The safety gates,
authorization boundaries, and explicit local/remote/deployed verification steps
supplement the sources' simplified command examples.
