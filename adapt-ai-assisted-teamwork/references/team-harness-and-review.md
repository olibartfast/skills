# Team Harness and Risk-Tiered Review

Reference for `adapt-ai-assisted-teamwork`. Complements the course framework with
practitioner guidance from two sources:

- [AI harness for software engineering teams](https://newsletter.agentengineering.co/p/ai-harness-for-software-engineering)
  by Tanya D'cruz and Adrián González Sánchez (Agentic Engineering, October 15, 2026).
- [How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic)
  by Addy Osmani, Morgan Westlee Lunt, and Qing Wang (Claude Code team, October 15, 2026).

These are practitioner accounts, not independent controlled studies. The Claude Code article
describes one company's workflow and reports its own results; adapt the practices rather
than copying them wholesale.

## Why attention is the constraint

Once agents make code cheap to produce, the scarce resource shifts to **human attention**
needed to specify, verify, and decide. The Agentic Engineering article calls the gap between
what AI produces and what a team can responsibly attend to the **cognitive attention
deficit**. It cites DORA's 2025 finding that AI amplifies an organization's existing system
rather than fixing it, and a METR randomized trial in which experienced developers were
reported as slower with AI on real tasks while believing they were faster.

The practical implication is not "add more review" or "remove review." Allocate attention
deliberately: automate checks for what machines can verify, and spend human attention on
ambiguity, risk, architecture, taste, and accountability. Unmanaged review load also causes
review fatigue and burnout, and people may start approving work they would previously have
questioned.

## Five components of a team AI harness

A harness is the reusable set of artifacts and rules around the agents, not a product to buy
and not a stronger model. It directs agent capability and protects human attention.

| Component | What good looks like | Failure if missing |
| --- | --- | --- |
| **Durable driving artifacts** | Co-authored specs for ambiguous or higher-stakes work; executable tests for crisp logic; Given/When/Then scenarios for user-facing behavior; mockups. Anything beyond an ephemeral prompt can be reviewed, reproduced, and handed to a colleague | Intent lives only in a private chat or someone's memory; handoffs leak context and every reviewer reconstructs the "why" |
| **Machine-checkable guardrails** | Tests written after humans define correctness, evaluation suites, policy checks, linters, and CI gates. Repeated review comments become tests, lint rules, hooks, or reviewer instructions | "Almost right" output passes through tired human review; reviewers repeat the same manual checks as volume grows |
| **Engineering memory** | Current decision records and concise docs, mandatory in sensitive areas rather than aspirational everywhere. Test: if the author and chat session disappear, does the "why" survive? | The same questions are relitigated; parallel builders make incompatible assumptions; nobody holds the full picture |
| **Attention gates** | Named reviewer assigned when work begins; WIP limit on the review stage; explicit confidence thresholds that let an agent abstain or escalate instead of guessing | An unassigned review queue grows without an owner; old WIP limits still sit on implementation while review is uncapped; a plausible wrong suggestion is cheaper to prevent than to unwind |
| **Delegation rules** | A short written page stating which decisions the agent owns, which need a named person, and how to escalate | Decisions nobody owns cause the costliest failures; humans are interrupted for trivial choices or bypass irreversible ones |

### Extend the delegation test with ambiguity

The course's six-factor framework delegates by **Blast Radius × Reversibility**. The harness
article adds a third question: **How ambiguous is the specification?**

- If a decision is reversible, contained, and clearly specified, let the agent decide and stop
  spending human attention on it.
- If it is irreversible, far-reaching, or ambiguous, assign it in advance to a named person.

This is a safety overlay, not a change to the course matrices: a mid-matrix project can still
need an explicit human decision when the acceptance criteria are unsettled.

## Start with the leakiest seam

Measure **time to first review**, **review duration**, and **rework rate** when the review
queue grows while releases stay flat. Then fix the worst leak first; do not implement all five
components at once.

- Review drowning → assign a reviewer of record and add a WIP limit on Review.
- Rework climbing → strengthen specs or acceptance criteria before implementation.
- Repeated questions or inconsistent decisions → add decision records in the most sensitive
  areas.
- Ambiguous agent behavior → write one page of delegation rules and escalation thresholds.

The gates move with the constraint: fewer gates directly in front of the keyboard, more
around specification, verification, and decisions.

## Risk-tiered review at agent speed

The Claude Code team describes moving most code reading to machines while keeping humans on
the hook for risk and outcomes. They report that from June to September 2026, merged pull
requests more than doubled while the share reverted fell by more than 40%. Treat those numbers
as a single-team result with guardrails, not as a generic promise.

### Measure review for human time and safety

Optimize the minimum human review that does **not** increase reverts or incidents. Track:

- human approvals per PR (median and 95th percentile);
- human comments and time a PR waits on a person;
- rounds-to-pass and review duration;
- revert and incident rates as guardrails — if those rise, human time was moved, not saved.

"Do a human read every line?" is an imprecise proxy for "what could go wrong with this
change, and which automated or human check should catch it?"

### The layered flow

| Layer | Practice |
| --- | --- |
| **1. Verify before opening a PR** | Define what "correct" means before tests are generated. Give agents runnable checks — tests, build, screenshot/design comparison, end-to-end behavior — and ask for output instead of "done." Run a fresh-context review of the diff. Put stable project instructions in a short repo file such as `AGENTS.md` or `CLAUDE.md`. Add review guidance (`REVIEW.md`) covering what failure looks like, nits to avoid, ignored paths, and a requirement for file-and-line evidence. When a comment repeats, fix the source: skill, lint rule, instruction file, or check. For probabilistic AI/LLM output, use eval-driven verification; see [verification-practices.md](verification-practices.md) |
| **2. AI review on every PR** | Review the diff against the whole repository and the PR's stated intent: does it solve the problem, fit the system, avoid breaking something else? For bug fixes, look for the root cause. Multiple finder agents can review in parallel, with separate verifier agents filtering false positives. Sort findings by severity and classify them (for example important, nit, pre-existing). Every finding must be fixed or resolved with a reason |
| **3. Blocking automated checks** | Require CI, lint, types, tests, build, and automated security review. A PR cannot merge with unresolved blocking findings. Use a PR template with **Testing**, **Risk**, and **How to revert**. Keep the rules that gate changes on a protected branch; a change must not be able to modify the checks that judge it |
| **4. Human approval scaled by risk** | Match effort to the change, not the author's identity or title. For example: low-risk docs/internal/flagged changes may merge on green automated checks for trusted authors; ordinary or sensitive changes need one human; the highest-risk code and sensitive paths need two. A change classifier can suggest the tier, but some paths always require a person. Never count an agent approval as a required human approval, and tie approvals to a specific commit |
| **5. Merge and release safely** | Use a merge queue, feature flags, internal-first or staged rollout, and one-step rollback. Make rollback authority explicit. Mistakes will still reach production; optimize detection and recovery as well as prevention |
| **6. Learn from escapes** | Turn incidents and reverts into an evaluation set for the reviewer and checks. Measure reviewer comment noise by how authors respond (fixed, wrong, intentional, ignored). Improve the reviewer, instructions, or tests at the source |

### Make review converge

Agent authors and agent reviewers can keep each other busy indefinitely; the Claude Code
article describes one PR exceeding fifty review/fix rounds overnight. Bound the loop:

- cap review rounds — after a few passes, send the author back to reconsider the approach;
- re-review only the new diff after the first passes;
- flag the class of bug so the author fixes every instance, not one line;
- do not repeat findings already posted;
- track rounds-to-pass alongside defect recall.

### Keep human ownership and shared context

Even when most reading is automated, people remain accountable for:

- deciding whether to build the change at all — direction, scope, and taste;
- high-risk areas such as billing, auto-updaters, CI workflows, and architecture patterns;
- reading the evidence (test output, command result, screenshot, reviewer findings);
- owning the outcome. "You land it, you own it" works when changes are small, reversible,
  and blast radius sets the review bar — and incident review examines the system, not blame.

To preserve shared understanding without reading every trivial diff, ask an agent for an
explainer of the module being changed, keep work visible in open channels, and use short
summaries plus evidence rather than line-by-line reading as the default.

## Adoption checklist

Adapt tools and thresholds to your repository and compliance obligations.

**Before the PR**
- Give agents runnable verification commands listed in concise repo instructions.
- Run local AI review and security review, or a fresh-context subagent review.
- Maintain review guidance that captures repeated comments; fix recurring issues at the
  source.

**On every PR**
- Require CI and a PR template with Testing, Risk, and How to revert.
- Add an AI reviewer on one repository first, tune its instructions for a few weeks, then
  widen.
- Add automated security review and require every review thread resolved before merge.
- Match review depth to risk; cap rounds and avoid re-reviewing unchanged diffs.

**Approval and release**
- Write risk tiers based on the change, starting strict and loosening only with evidence.
- Keep lighter paths limited to trusted authors; use code-owner rules and branch protection
  for sensitive paths.
- Never let bot approval satisfy a human requirement; invalidate approval on new commits.
- Use merge queues, flags, staged rollout, fast rollback, and explicit on-call ownership.

**After release**
- Convert incidents and reverts into evaluation cases.
- Measure human approvals, comments, wait time, rounds, reverts, and incidents together.
