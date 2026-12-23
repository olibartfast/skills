# Glossary

Reference definitions for `adapt-ai-assisted-teamwork`. Adapted and paraphrased from the
DeepLearning.AI course glossary for
[Adapting Teamwork for AI-Assisted Software Development](https://www.deeplearning.ai/courses/adapting-teamwork-for-ai-assisted-software-development/lesson/k293hq/%5Boptional%5D-glossary).
Terms marked as additions are general industry terms not taught in the course.

## 1. Foundations

- **Agentic coding** — Building software with AI agents that plan and produce code largely on
  their own while a person directs the work, keeps changes scoped, and checks the result.
- **AI agent** — An AI system that takes multi-step actions toward a goal, such as reading a
  codebase, writing code, and running tests with limited step-by-step instruction. Distinct
  from a chat assistant, which answers one request at a time.
- **AI-native team** — A team whose composition, workflow, and decision rules were designed
  around AI. Giving each person an AI assistant does not by itself make a team AI-native.
- **Individual productivity** — How much one person gets done. AI coding tools raise this
  quickly because each developer can produce code faster.
- **Team productivity** — How much the whole team delivers, measured by outcomes that reach
  customers, such as features shipped. It does not rise automatically with individual
  productivity because work still passes through review, testing, approval, and release.
- **Local optimization** — Speeding up one person's or one stage's work without improving the
  end-to-end flow. It leaves team throughput unchanged when the constraint is elsewhere.
- **Software development lifecycle (SDLC)** — The stages software passes through. A common
  seven-stage model: plan (scope, goals, requirements), analyze (detailed requirements),
  design (architecture and specification), implement (write and debug code), test (find
  defects, control quality), deploy (put into production), and maintain (ongoing fixes and
  improvements).
- **Sprint** — A short, fixed time box in agile development during which a team completes a
  set of work. Often the unit for measuring throughput, such as PRs opened or features
  released per sprint.
- **Greenfield project** — A project started from scratch with no existing code to work
  around.
- **Brownfield project** — A project that builds on or changes an existing system, so new
  work must fit what is already there.
- **Minimum viable product (MVP)** — The simplest version of a product that can be released to
  learn from real use. Distinct from a prototype: an early model built to test an idea, often
  thrown away.
- **Teamwork (course sense)** — Four things that shape how a team operates: composition (who
  is on it), workflow (how work moves), decision owners (who decides what), and bottlenecks
  (where work gets stuck).
- **Token maxing** — Maximizing AI token consumption and treating higher usage as evidence of
  productivity. More tokens or generated code is not more value if the team cannot review,
  test, and ship it.
- **Pull request (PR)** — A request to merge code changes into the main codebase after
  review. Smaller PRs are easier to review; review queues form here.
- **Code review** — A teammate or AI tool reading changes before merge for bugs, style,
  security issues, and missing tests. Distinct from testing, which runs the code rather than
  reading it.
- **Quality assurance (QA)** — The broader set of activities, including testing, reviews, and
  process controls, that gives confidence software meets quality requirements. Code review
  and testing are parts of QA.
- **Edge case** — An unusual or extreme situation a feature must still handle correctly. AI
  is good at enumerating them; a human decides which matter.

## 2. Bottlenecks and warning signs

- **Bottleneck** — The step in a process that limits how fast the whole process can go.
  Speeding up other steps changes nothing until the bottleneck is fixed.
- **Review queue** — The pile of changes waiting to be reviewed. It grows when AI produces code
  faster than people can review it.
- **Time to first review** — How long a PR waits before anyone starts reviewing it. A rising
  value is the clearest sign that review capacity has not kept up.
- **Rework rate** — The share of work marked done that later has to be redone, reverted, or
  rolled back, before or after release. A high rate means problems are slipping through the
  first pass.
- **Rubber-stamping** *(general term, not taught in the course)* — Approving changes without
  really reading them, typically when reviewers are overloaded. It feeds rework and technical
  debt.
- **Technical debt** — The extra cost paid later for shortcuts or poor-quality code written
  now; like financial debt, it keeps charging interest until addressed.
- **Kanban board** — A board showing work as cards moving through columns such as To Do, In
  Progress, Review, and Done. It makes piles of work visible.
- **Work-in-progress (WIP) limit** — A cap on how many cards may sit in one column at once.
  When a column exceeds its limit, the team prioritizes clearing it before starting new work.
  A review-stage limit applies the same idea to review; old limits set when implementation
  was the bottleneck should be revisited.
- **Analysis paralysis** — Spending so long comparing options that no decision is made and no
  code is written. One way out is to let AI build several candidate solutions in parallel
  and then choose. The opposite failure, too little planning, causes rework.
- **Context leak** — Useful information lost when work passes from one person to the next.
  With AI it is worse because reasoning often stays in a private agent chat nobody else can
  read.
- **Coordination overhead** — Time spent aligning people (meetings, specs, emails, handoffs)
  rather than building. It grows when coding accelerates because deciding what to build and
  keeping everyone aligned become the constraint.
- **Drift** — Team members each making reasonable local decisions that no longer fit
  together because nobody has the full picture. It appears as overlapping merges and
  inconsistent product behavior. Related to *divergence*: drift concerns decisions,
  divergence concerns parallel work output.
- **Team memory** — Shared, written-down context (logs, docs, decision records, even
  dedicated agents) recording what was decided and why. The main defense against drift and
  context leaks.
- **Critical path** — The chain of dependent steps that sets the earliest possible finish
  date. If code takes a day but legal approval takes two weeks, legal is on the critical path.
- **Non-engineering bottleneck** — Delay caused by a team outside engineering, such as
  design, legal, compliance, or marketing. It often comes from mismatched priorities, and more
  shipped features mean more design, privacy, and marketing work. The fix is to involve and
  staff those teams early.

## 3. Team composition

- **Team composition** — Which roles are on the team and how responsibilities are split.
  With AI it is a design choice, not something a team has to inherit and keep.
- **Specialist** — Someone with deep expertise in one narrow area, such as front end, back
  end, design, or QA.
- **Generalist (builder)** — Someone with real depth in at least one area who uses AI to work
  credibly in others. The model is depth plus AI-extended breadth, not shallow knowledge of
  everything; the depth is what lets them notice wrong AI output in a neighboring area.
- **Cross-functional squad** — A team with a dedicated owner for every discipline (product,
  front end, back end, design, QA), each supported by AI. It gives deep coverage, clear
  ownership, and independent review, but adds handoffs, meetings, context leaks, and idle
  specialists. Fits highly regulated work.
- **PM–engineer partnership** — A small core of one product manager and one engineer
  (sometimes more engineers) with generalist skills, working in a tight loop with almost no
  handoffs and near-zero decision latency, bringing in designers or QA as needed. Review
  capacity is limited and the setup depends on the pair working well together. In some
  startups the roles merge into one person: a solo builder or product engineer.
- **Builder-oriented team** — A team made mostly of generalists, each carrying a slice of
  the project end to end, usually without a dedicated PM. Fewest handoffs and least lost
  context, but gaps appear where real depth is needed and merging parallel work can conflict.
  Fits low-stakes projects.

## 4. Collaboration workflows

- **Collaboration workflow** — How team members work together as work moves along. Distinct
  from the *workflow process*, which is about how the product gets built. Any collaboration
  workflow can combine with any process, though some pairs fit better.
- **Handoff** — The moment one person or stage passes work to the next. Every handoff is a
  chance to lose context.
- **Sequential handoff** — Work makes one pass through the stages in order, like a relay
  race. Easy to manage, but it moves only as fast as its slowest handoff, context leaks at
  each step, and feedback arrives late. Suits cross-functional teams and non-urgent projects.
- **Iterative co-authoring** — Two people, usually PM and engineer, write and refine one
  shared artifact (often a spec) in short cycles. Context stays in one place and
  misunderstandings surface while cheap to fix. Does not scale past a small group, needs a
  tie-breaker for disagreements, and fits tightly coupled work that cannot be parallelized.
- **Parallel team collaboration** — Work is split into slices, each builder works a slice
  with their own agents (fan out), and results are brought together (converge). Yields the
  most output in the least time, but integration and review become the bottleneck. Needs a
  clear split and a driving artifact agreed beforehand.
- **Divergence** — Two builders producing work that is reasonable on its own but incompatible
  when combined. A risk of parallel collaboration; differs from *drift*, which concerns
  decisions made locally.
- **Driving artifact** — The shared document or reference everyone agrees on before parallel
  work begins so each slice fits the others. A spec is the most common example.

## 5. Workflow processes

- **Workflow process** — The method structuring how the product gets built and which artifact
  drives the work. Early-stage work tends to favor informal processes because speed of
  learning matters most; as a product matures, teams move to more rigorous ones.
- **Specification (spec)** — A written description of what is being built and why. A good one
  removes ambiguity before it becomes code and is the best prompt you can give an agent.
- **Acceptance criteria** — The conditions a feature must meet to count as done.
- **Prompt-driven development (vibe coding)** — Building through a live conversation with an
  AI agent. Starts fast and suits prototypes and MVPs where the goal is unclear and results
  are easy to undo. The spec lives in chat, so it cannot be reviewed or reproduced.
- **Demonstration-driven development** — Using examples such as mockups or sample outputs as
  the main input. Agents generalize well from examples, so it suits UI and style matching
  when the target is clear and work is reversible.
- **Spec-driven development** — Writing a human-readable specification early, with AI's help,
  and building from it. The default for serious work: it captures the reasons behind the
  project, aligns cross-functional teams, and guards agents. Fits work where how to build it
  is uncertain or mistakes are hard to undo.
- **Behavior-driven development (BDD)** — Describing user-facing behavior as Given / When /
  Then scenarios with clear acceptance criteria. Helps when you know roughly what you are
  building but details are not fully worked out, regardless of reversibility.
- **Test-driven development (TDD)** — Writing executable tests first (they fail), then
  implementing until they pass, and treating the work as finished when they do. Fits
  projects with a very clear specification and a mostly irreversible outcome. Processes can
  be combined, for example mockups for visuals plus a spec for precision.
- **Executable test** — A test a machine can run that passes or fails on its own. AI can
  generate thousands of passing tests that check the wrong behavior, so define what
  "correct" means before tests are written.

## 6. Decision ownership

- **Decision owner** — The person accountable for a particular decision. Everyone should
  know who this is before the project starts, not after something goes wrong; otherwise
  decisions are made late or by whoever happens to be in the room.
- **Subject matter expert (SME)** — The person with the deepest knowledge of a topic and
  therefore the best placed to judge a call in that area.
- **Centralized decisions** — One owner makes the call across the whole project. Good when
  stakes are high and consistency matters; the risk is that this person becomes the
  bottleneck and lacks expertise in some areas.
- **Distributed decisions** — Decisions are pushed to whoever is closest to the work, usually
  the SME. Great for speed and parallel work; the risk is drift.
- **Hybrid decisions** — Distributed by default, with escalation to a central owner for
  high-stakes calls. Most real teams end up here, and it works only if the escalation line is
  clear. Otherwise the team gets the slowness of centralized decisions and the drift of
  distributed ones at once.
- **Escalation** — Sending a decision to a higher-level owner because it is too risky or too
  broad to make locally.
- **Decision latency** — The time between a decision being needed and being made. Nearly
  zero in a tight PM–engineer loop; grows with every handoff or unclear owner.
- **Lead, contribute, consult** — A way to assign roles at each lifecycle stage: one person
  leads, some contribute, some are consulted. A lighter version of RACI (Responsible,
  Accountable, Consulted, Informed). Exactly one leader per stage; the leader can differ
  between stages and is whoever is best placed to judge that call, not necessarily the
  highest title.
- **Levels of AI delegation** — How much decision power the AI gets: the AI decides, the AI
  proposes and a human ratifies, or a human decides. AI is good at widening the option
  space, but it cannot be responsible for the consequences.
- **Ratify** — To review a proposal and formally approve it. In the middle delegation level,
  the AI brings options and a human signs off.
- **Human in the loop** — A person who reviews, approves, or can override an automated step
  before it takes effect.
- **Human bottleneck** — Delay created by requiring human sign-off where it reduces no real
  risk, such as approving low-stakes, reversible work.
- **Human steering** — Brief human check-ins that redirect an agent during long runs. A small
  amount of person time is usually far cheaper than the cost of an agent heading the wrong
  way unattended.
- **Rollback** — Reverting a release to its previous working state. Agree in advance who may
  roll back and what level of damage justifies it rather than negotiating during an incident.
- **The 3:00 a.m. test** — A check for ownership gaps. Pick a recently shipped feature and
  ask who may roll it back at 3:00 a.m. without asking anyone. If answering takes more than
  about five seconds, or two people answer differently, there is a gap. Also ask who is
  paged, whether they know the feature, and whether the rollback threshold was agreed
  beforehand.

## 7. Evaluation framework

- **Evaluation framework** — A scoring tool for choosing how to organize a team for a given
  project. Score six inputs from 1 to 5; four recommendations come out: team composition,
  collaboration workflow, workflow process, and level of AI delegation. It is a starting
  point for discussion, not a rule, and any deviation needs only a reason.
- **Blast radius** — How much damage a mistake could cause, whether technical (outages,
  corrupted data, security holes, failures that spread to other systems) or regulatory
  (privacy, legal, or policy exposure). A low score is an isolated internal prototype; a high
  score is a regulated filing.
- **Team breadth** — Whether the available people are narrow specialists or generalists who
  cover many roles.
- **Coupling** — How much the pieces of work depend on each other. Low coupling means work
  splits into parallel slices; high coupling means one tightly linked block.
- **Urgency** — The balance between shipping fast and getting quality right first.
- **Spec ambiguity** — How clearly the team knows what "done" looks like. A low score means a
  crisp, well-defined spec; a high score means an unclear one.
- **Reversibility** — How costly it is if the work turns out to be wrong. On the interactive
  framework's scale, **1 = irreversible or very costly to undo** and **5 = easily reversible**.

> **Scale-direction note:** The course glossary text says "Easy to undo scores low; hard or
> impossible to undo scores high." That conflicts with the course's interactive Evaluation
> Framework, its slider anchors (`1 Irreversible` → `5 Reversible`), and the recommendation
> matrices used by this skill. `evaluate-teamwork.py` follows the interactive tool:
> **1 = irreversible, 5 = reversible**. Always state the anchor you are using and do not mix
> the two directions.

### Input-to-recommendation mapping

| Inputs | Recommendation |
| --- | --- |
| Blast Radius and Team Breadth | Team composition |
| Coupling and Urgency | Collaboration workflow |
| Blast Radius and Reversibility | Level of AI delegation |
| Spec Ambiguity and Reversibility | Workflow process |
