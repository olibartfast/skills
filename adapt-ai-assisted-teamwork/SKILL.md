---
name: adapt-ai-assisted-teamwork
description: Redesign software teamwork for AI-assisted development using a six-factor evaluation framework and operating harness covering team composition, collaboration workflow, workflow process, decision ownership, AI delegation, and risk-tiered review. Use when AI coding has shifted bottlenecks to review, integration, testing, planning, or coordination; when deciding how to organize a team, adopt pods or full-stack roles, or redesign code review; or when deciding which decisions agents may make and what to change first.
---

# Adapt AI-Assisted Teamwork

AI speeds up implementation, but a team's throughput improves only when handoffs, decision
rights, review capacity, and planning keep pace. Use this skill to diagnose where work now
queues and choose a fit-for-purpose setup for a specific project or feature.

Adapted from the DeepLearning.AI short course
[Adapting Teamwork for AI-Assisted Software Development](https://www.deeplearning.ai/courses/adapting-teamwork-for-ai-assisted-software-development)
(built with Microsoft, taught by Adrián González Sánchez, updated 2026-12-16), rather than
reproduced. The framework is a structured conversation starter, not a validated predictor;
use judgment and override recommendations when local evidence justifies it. Further informed
by practitioner work on team harnesses, risk-tiered code review, AI-first pods, expanded
roles, and layered verification practices (TDD, BDD, ADD/ATDD, SDD, EDD); see
[references/sources.md](references/sources.md) for links and evidence caveats.
Terminology and scoring anchors are defined in [references/glossary.md](references/glossary.md).

## Boundary

- **This skill owns:** team-level diagnosis and design — team composition, collaboration
  workflow, workflow process, decision ownership, AI decision-delegation boundaries,
  bottleneck intervention, and incremental team-process experiments.
- **`choose-agent-workflow` owns:** coordination topology for a specific AI task (one agent,
  code-driven workflow, parallel workers, verification, hierarchy).
- **`orchestrate-ai-coding-workflows` owns:** execution mechanics — model routing, handoff
  packets, permissions, enforced boundaries, and run measurement.
- **`apply-spec-driven-development` owns:** producing and maintaining the specification
  artifacts (`mission.md`, `requirements.md`, `plan.md`, `validation.md`) when spec-driven
  development is selected.
- **`design-ai-systems` owns:** production AI/ML system architecture when the product being
  built is itself an AI system.
- **`audit-agent-platform` owns:** security, isolation, identity, and kill switches for
  persistent or multi-agent platforms.

## Choose the task

- **Diagnose a slowdown:** explain why individual AI gains are not reaching delivered
  features.
- **Design a setup:** pick composition, collaboration, process, and delegation for a
  project, feature, or team.
- **Review or retrofit:** assess an existing workflow and choose the smallest next change.
- **Plan an experiment:** define one-sprint process changes with baseline and success signals.

If the user asks only for a recommendation, stop at the recommendation and experiment plan;
do not reorganize people or edit repositories unless separately asked.

## Follow the workflow

### 1. Define the unit of analysis and gather signals

Evaluate one project, product, or feature at a time; the same team can need different setups
for different features. Collect the baseline before choosing a pattern:

- **Delivery:** PRs opened and merged per sprint, features released per sprint, cycle time.
- **Flow:** time to first review, review duration, review queue depth, work-in-progress age,
  handoff waits, review rounds-to-pass.
- **Quality:** rework or rollback rate, escaped defects, revert and incident rates, compliance
  incidents.
- **Coordination:** planning duration, meetings, unresolved decisions, merge conflicts.
- **Cross-team waits:** design, legal, compliance, marketing, or security approval time.
- **Human attention:** human approvals and review comments per PR (median and high percentile),
  wait time on people, intervention count, time spent steering or repairing agent output, and
  signs of review fatigue.

Separate activity from value: more PRs or tokens is not the goal. When a baseline is
missing, say so and use qualitative symptoms; do not invent numbers. AI tends to amplify the
existing operating system, so faster code generation does not fix weak ownership, missing
checks, or overloaded reviewers. If AI coding has been added without changing the workflow,
look for the characteristic pattern: implementation got faster, while review queues, rework,
planning delays, or approval waits grew.

### 2. Score the six project inputs from 1 to 5

Score the project's current reality, not the team's self-image, and record the evidence or
assumption behind each score.

| Input | 1 | 5 | What it drives |
| --- | --- | --- | --- |
| **Blast Radius** | Low stakes, such as a prototype | Regulated, legally sensitive, or high risk of technical damage | Composition, AI delegation |
| **Team Breadth** | Specialists in narrow lanes | Generalists who span multiple roles | Composition |
| **Coupling** | Parallelizable slices | Tightly coupled block of work | Collaboration |
| **Urgency** | Non-urgent; quality and correctness first | Urgent; speed to ship matters | Collaboration |
| **Spec Ambiguity** | Crisp; "done" is clear | Unclear; the problem or solution is still being discovered | Process |
| **Reversibility** | Irreversible or very costly to undo | Easily reversed | Process, AI delegation |

Watch the axis directions: high Team Breadth means generalists, high Urgency means urgent,
and high Reversibility means easy to undo. Compute recommendations with the bundled script:

```sh
python3 scripts/evaluate-teamwork.py \
  --blast-radius 3 --team-breadth 3 --coupling 3 \
  --urgency 4 --spec-ambiguity 4 --reversibility 3
```

Add `--json` for machine-readable output. The exact matrix rules, tables, and worked case
study are in [references/evaluation-framework.md](references/evaluation-framework.md).

### 3. Turn the four outputs into a provisional setup

| Recommendation | Inputs | Patterns |
| --- | --- | --- |
| **Team composition** | Blast Radius × Team Breadth | Cross-functional squad, PM–Engineer partnership, Builder-oriented team |
| **Collaboration workflow** | Coupling × Urgency | Sequential handoffs, Iterative coauthoring, Parallel team collaboration |
| **Workflow process** | Spec Ambiguity × Reversibility | Prompt-driven, Demonstration-driven, Spec-driven, Behavior-driven, Test-driven |
| **AI delegation level** | Blast Radius × Reversibility | AI decides, AI proposes + human ratifies, Human decides |

Treat the result as a baseline to discuss and tailor. Patterns can be combined: for example,
demonstration mockups can feed a spec, and a process can become more rigorous as a product
matures. Document any override and the reason. Details and trade-offs for each pattern are in
[references/team-design-and-bottlenecks.md](references/team-design-and-bottlenecks.md).

Small cross-functional "pods" of humans plus agents, and merged roles such as full-stack
builders, are common variations around these patterns. They can reduce handoffs, but a pod is
not a substitute for defined ownership, decomposition, specialist depth, or review capacity.
See [references/pods-roles-and-leadership.md](references/pods-roles-and-leadership.md) for the
external perspectives and caveats.

### 4. Assign decision ownership and AI boundaries

- Choose **centralized**, **distributed**, or **hybrid** decision ownership. Hybrid is common:
  distribute ordinary calls to the person closest to the work, and escalate high-stakes calls
  to a named owner. An unclear escalation line produces the slowness of centralization and
  the drift of distribution.
- Map the seven stages — Plan, Analyze, Design, Implement, Test, Deploy, Maintain — to a
  single **lead** per stage, plus contributors and consulted roles. The lead can differ by
  stage and should be whoever is best placed to judge that call, not automatically a title.
  Clarify this before work starts.
- Run the **3 a.m. test** on a recently shipped feature: who gets paged, who understands the
  feature, who may roll back production without asking, and what threshold was agreed in
  advance? If the answer takes more than five seconds or two people disagree, ownership is
  unclear.
- Set AI delegation from the matrix: AI may decide low-stakes reversible work; AI proposes
  and a human ratifies in the middle; humans decide high-blast-radius or irreversible work.
  Add a third safety check: if the specification is highly ambiguous or the decision is
  far-reaching, assign it to a named human even when the two-factor matrix sits in the middle.
  AI can expand options and draft artifacts, but it cannot bear the consequences.
- Delegate broad agent work with mid-flight steering rather than waiting until the end. A
  short human check while work is still in progress is usually cheaper than discovering a
  wrong direction after a long unattended run. Assign the reviewer and decision owner when
  work begins; an unassigned queue is not ownership.

### 5. Diagnose bottlenecks and choose interventions

Match observed symptoms to likely root causes before changing the process:

| Symptom | Likely cause | Starting intervention |
| --- | --- | --- |
| Review queue and time to first review grow | Human review capacity does not scale with AI output | Add AI review and blocking security/CI checks; assign a named reviewer; tier human approval by risk; cap the Review stage with a WIP limit; require smaller changes and cap review rounds |
| Rework and rollback rate rise | AI was given decisions that belong to humans, or implementation started before alignment | Clarify decision rights, slow planning enough to align, create a shared spec or driving artifact |
| Planning never ends before code starts | Endless debate over options with no decision rule | Timebox decisions; have AI prototype multiple options in parallel, then choose |
| Teams wait for someone to make the final call | Decision ownership and rollback criteria were never assigned | Name the owner per stage and pre-agree rollback authority and thresholds |
| Overlapping merges and product inconsistency | Silos and private AI chats hide the full picture | Maintain shared team memory in decision records, docs, logs, and agent context; assign integration ownership |
| Design, legal, marketing, or compliance delays dominate | Engineering sped up but dependent teams were not staffed or brought in early | Involve dependent teams at planning, align priorities, and staff review capacity |

Revisit old WIP limits: a cap created when implementation was the bottleneck may now sit on
the wrong column. Move constraints to the actual bottleneck and measure the effect. Full
symptom, root-cause, and intervention details are in
[references/team-design-and-bottlenecks.md](references/team-design-and-bottlenecks.md).

### 6. Build a shared team harness around scarce human attention

Once code generation is cheap, attention spent on specifying, verifying, and deciding is the
constraint. Build reusable artifacts and rules so judgment goes where it matters:

- **Durable driving artifacts:** specs, tests, Given/When/Then scenarios, mockups, and
  decisions that survive beyond an ephemeral agent chat and can be handed to a colleague.
- **Machine-checkable guardrails:** tests, CI, linting, evaluations, and security/policy
  checks. Define what "correct" means before generating tests, and keep the checks that gate a
  change outside that change's reach.
- **Engineering memory:** current decision records and docs; if the author and chat session
  disappeared, would the "why" survive?
- **Attention gates:** a named reviewer from kickoff, a WIP limit on the review stage, and
  explicit thresholds for when an agent should abstain or escalate instead of guessing.
- **Delegation rules:** a short written page covering agent-owned decisions, human-owned
  decisions, and escalation paths.

Choose verification by the failure you are preventing: TDD for deterministic code, BDD for
domain behavior, ADD/ATDD for pre-code agreement on "done," SDD to anchor agent work, and EDD
for probabilistic AI/LLM output. These are complementary layers, not competing labels; for AI
features, do error analysis on traces before writing evals. See
[references/verification-practices.md](references/verification-practices.md).

Move verification before the pull request, make AI review routine, and tier human approval by
the risk of the change rather than by title. Do not require line-by-line human reading of
everything, and never let an agent approval fill a required human slot. Start with the leakiest
seam instead of building all five components at once. See
[references/team-harness-and-review.md](references/team-harness-and-review.md) for the
five-component harness, adaptation checklist, and the Claude Code team's risk-tiered review
practices.

### 7. Change one or a few things per sprint

Avoid a big-bang reorganization. Close the leakiest seam first — for example, a WIP limit and
named reviewer if review is drowning, stronger specs if rework is climbing, or decision records
if the same questions keep returning. Choose one or a few changes, keep the baseline, and
compare the same signals after a sprint or two:

- change: what was altered, for which project, and who owns it;
- expected signal: metric or observable behavior that should move;
- guardrails: quality, compliance, human workload, or cross-team impact that must not worsen;
- decision rule: continue, adjust, or revert based on the comparison.

Iterate as evidence accumulates. If a recommendation conflicts with a real constraint, record
the deviation and what evidence would cause the team to revisit it.

### 8. Produce the deliverable

Adapt depth to the request, but a complete teamwork review includes:

1. **Context and evidence:** unit of analysis, baseline metrics or qualitative symptoms,
   assumptions, and missing data.
2. **Six-factor scorecard:** score and rationale for each input.
3. **Recommended setup:** composition, collaboration workflow, workflow process, and AI
   delegation level, with trade-offs, any pod/role-change implications, and any overrides.
4. **Decision ownership map:** centralized/distributed/hybrid choice, stage leads, escalation
   path, rollback authority, and AI decision boundaries.
5. **Bottleneck diagnosis:** prioritized root causes and interventions, including
   non-engineering constraints.
6. **Shared harness and review policy:** durable artifacts, automated check gates,
   decision-record memory, verification layers for deterministic code and AI/LLM output,
   named reviewers and review WIP limits, risk-tiered human approval, and rollback path.
7. **Incremental experiment:** smallest next change, owner, metrics, guardrails, review date,
   and revert condition.

## Anti-patterns

- Adding AI tools without changing teamwork, then concluding AI does not improve delivery.
- Using PR count, token spend, or lines of code as the productivity outcome.
- Applying one composition or process to every feature regardless of blast radius, coupling,
  ambiguity, reversibility, or available skills.
- Treating a "generalist" as shallow across every area; builder teams need real depth in at
  least one area plus AI-extended breadth.
- Launching parallel builders without a strong decomposition and an agreed driving artifact.
- Writing thousands of passing tests before defining what correct behavior is.
- Letting AI decide irreversible or high-blast-radius calls, or keeping human sign-off on
  low-stakes reversible experiments where it only creates a bottleneck.
- Treating "did a human read every line?" as the goal, or letting an agent approval substitute
  for a required human approval.
- Rubber-stamping approvals when reviewers are overloaded instead of fixing WIP limits, risk
  tiers, and automated checks.
- Trusting an agent's "tests passed" claim without running the suite and reading the
  evidence, or writing eval suites for imagined AI failures before error analysis.
- Allowing a change or agent to modify the checks that judge it, or letting agent-review loops
  run without a round cap.
- Declaring a hybrid ownership model without a clear escalation line.
- Renaming teams as "pods" or "full-stack builders" while removing specialist coverage,
  ownership, or review capacity.
- Reorganizing everything at once instead of measuring one or a few changes per sprint.
- Ignoring design, legal, compliance, marketing, and security until they become the critical
  path.

## References

- [references/evaluation-framework.md](references/evaluation-framework.md) — six inputs,
  exact matrix rules and tables, case-study scores, and incremental rollout.
- [references/team-design-and-bottlenecks.md](references/team-design-and-bottlenecks.md) —
  composition, collaboration, process, decision-owner, and bottleneck details.
- [references/team-harness-and-review.md](references/team-harness-and-review.md) — five-part
  team harness, attention gates, risk-tiered review, review convergence, and rollback.
- [references/verification-practices.md](references/verification-practices.md) — how TDD,
  BDD, ADD/ATDD, SDD, and EDD layer; choosing by failure risk; EDD error-analysis workflow.
- [references/pods-roles-and-leadership.md](references/pods-roles-and-leadership.md) — AI-first
  pods, expanded roles, full-stack builders, and leadership implications.
- [references/glossary.md](references/glossary.md) — definitions for the course's teamwork,
  bottleneck, composition, workflow, decision-ownership, and framework terms.
- [references/sources.md](references/sources.md) — annotated source list and evidence caveats.
- [scripts/evaluate-teamwork.py](scripts/evaluate-teamwork.py) — compute the four
  recommendations from six 1–5 scores.
