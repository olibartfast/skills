# Team Design and Bottlenecks

Reference for `adapt-ai-assisted-teamwork`. Synthesizes the patterns, decision-ownership
models, and bottleneck interventions from the DeepLearning.AI course
[Adapting Teamwork for AI-Assisted Software Development](https://www.deeplearning.ai/courses/adapting-teamwork-for-ai-assisted-software-development)
(Microsoft; Adrián González Sánchez), adapted into actionable guidance rather than reproduced.

## Four areas that define teamwork

1. **Team composition** — who is on the team and which roles exist.
2. **Team workflow** — the order of work and how people communicate; splits into:
   - **collaboration workflow** — how work moves between people;
   - **workflow process** — the structure and driving artifact of how the product is built.
3. **Decision owners** — who is accountable for each call and which calls AI may make.
4. **New bottlenecks** — where queues move once AI speeds up implementation.

AI raises individual productivity, especially in implementation. Team productivity improves
only when these four areas adapt; otherwise PRs pile up in review, rework grows, decision
latency rises, and non-engineering approvals become the critical path.

## Team compositions

| Pattern | Shape | Strengths | Costs and risks | Best fit |
| --- | --- | --- | --- | --- |
| **Cross-functional squad** | Dedicated specialists per discipline (PM, frontend, backend, design, QA) working in iterations; each person is AI-assisted within their lane | Deep coverage; clear ownership and familiar handoffs; strong independent review | More coordination, meetings, handoffs, and context leakage; specialists can idle on dependencies; rewards local optimization | High blast radius, regulated work, or genuinely specialist-heavy teams |
| **PM–Engineer partnership** | Small core of one PM and one or more generalist engineers using AI to extend their reach; specialists brought in as needed; can collapse to a solo product engineer | Tight loop, fast alignment, few handoffs, low decision latency | Small core must absorb large volumes of AI output; thin depth in some areas; fails if the PM–engineer relationship does not work | Mid-stakes, moderately broad teams; common in AI-native startups and small product teams |
| **Builder-oriented team** | Multiple generalists working in parallel on end-to-end slices; no dedicated PM or PM role assumed by a builder | Fewest handoffs; strong context continuity from spec through release | May miss deep expertise or compliance nuances; parallel merges can conflict without decomposition; needs a shared driving artifact | Low-stakes prototypes and experiments where the team is generalist-heavy |

A **generalist** here means a builder with real depth in at least one area who can operate
credibly across adjacent areas with AI support — not someone shallow everywhere. That depth
is what lets a builder notice when AI output is wrong in another area.

Small cross-functional **pods** of humans plus AI agents, and merged **full-stack builder**
roles, are related organizational patterns discussed in
[pods-roles-and-leadership.md](pods-roles-and-leadership.md). They often resemble the
PM–Engineer partnership or builder-oriented team, but require the same explicit choices about
ownership, specialist depth, decomposition, and review capacity.

## Collaboration workflows

| Pattern | How work moves | Strengths | Costs and risks | Best fit |
| --- | --- | --- | --- | --- |
| **Sequential handoffs** | One end-to-end pass through the seven stages, like a relay race; each stage hands to the next | Easy to manage; clear stage and current owner | Speed set by slowest handoff; context leaks at each handoff, especially reasoning trapped in an agent chat; feedback arrives late | Non-urgent work that can be sliced, often with cross-functional squads |
| **Iterative coauthoring** | PM and engineer co-own a shared artifact such as a spec, revisiting it in short loops across adjacent and non-adjacent stages | Context lives in one place; early feasibility and misunderstanding checks; a good spec becomes the agent's best prompt | Requires upfront planning; does not scale to large groups; disagreement stalls without a tiebreaker | PM–Engineer partnerships, tightly coupled specs, urgent work needing alignment |
| **Parallel team collaboration** | Decompose into slices, fan out to builders with their own agents, then converge for integration and review | Highest output in the shortest time when work is separable | Integration becomes the bottleneck; builders can make individually reasonable but incompatible choices; needs strong decomposition and a driving artifact agreed beforehand | Builder-oriented teams, urgent and parallelizable work such as experiments |

## Workflow processes

| Process | Driving input | Strengths | Costs and risks | Best fit |
| --- | --- | --- | --- | --- |
| **Prompt-driven / vibe coding** | Live conversation with an agent | Fastest start; good for exploration | Spec lives in chat, is short-lived, and is hard to review or reproduce | Unclear prototypes, MVPs, easily reversible work |
| **Demonstration-driven** | Examples and mockups | Agents generalize well from examples; a mockup can communicate more than prose | Examples can be incomplete or hide edge cases | UI and style matching with clear specs and reversible work |
| **Spec-driven** | Human-readable living specification, often drafted with AI | Removes ambiguity before code; captures the "why"; aligns cross-functional readers; acts as an agent guardrail | Spec can become stale if not kept living; overkill for trivial reversible probes | Unclear or serious work that is not easy to reverse; common default for production features |
| **Behavior-driven** | Given/When/Then scenarios and acceptance criteria | Makes expected behavior concrete without prescribing implementation | Scenarios can miss non-functional or edge behavior | When the team knows roughly what to build but not all details, regardless of reversibility |
| **Test-driven** | Executable tests written first; implementation completes when tests pass | Strong protection when correctness matters and outcomes are irreversible | Passing tests can encode the wrong behavior if "correct" was never defined | Clear specifications and moderate-to-low reversibility, such as regulated calculations |

Any collaboration workflow can be paired with any process, though some pairings fit better.
Processes can also be mixed: use mockups alongside a spec to combine visual clarity with
precision.

Verification practices layer across these processes rather than replacing them: TDD verifies
deterministic code, BDD verifies behavior, Acceptance-Driven/ATDD makes agreement on "done"
explicit before code, SDD verifies an agent's work against a durable spec, and EDD uses evals
for probabilistic AI/LLM output. See
[verification-practices.md](verification-practices.md) for how to choose and combine them.

## Decision ownership

### Three ownership models

| Model | Description | Advantage | Risk |
| --- | --- | --- | --- |
| **Centralized** | One clear owner makes calls across the project | Consistency and accountability when stakes are high | Owner becomes a bottleneck and may lack subject-matter expertise |
| **Distributed** | Decisions go to whoever is closest to the work, usually the subject-matter expert | Speed and parallelism | Drift: locally reasonable choices become globally inconsistent |
| **Hybrid** | Distributed by default, with escalation to a central owner for high-stakes calls | Manages risk without centralizing every call; where many real teams land | Unclear escalation lines create the worst of both worlds: centralization's slowness plus distribution's drift |

### Seven-stage ownership map

Define who **leads**, **contributes**, and is **consulted** for each stage before the project
starts. A full RACI matrix is optional; clarity about one leader per stage matters more than
format.

| Stage | Core question |
| --- | --- |
| Plan | Scope, goals, requirements |
| Analyze | Detailed requirements |
| Design | Architecture and specifications |
| Implement | Writing and debugging code |
| Test | Quality control and defect removal |
| Deploy | Releasing to production |
| Maintain | Ongoing fixes and improvements |

Every stage has one leader responsible for the final call, but the leader can vary by stage
and need not match a job title — choose whoever is best placed to judge that call. The course
illustrates Plan led by the PM with engineering contributing and design consulted, and
Analyze led by engineering with PM and design contributing and QA consulted. Every team
member should know the leader before work starts, not after something goes wrong.

### The 3 a.m. test

Pick a feature shipped in the last month and ask:

- Who gets paged?
- Do they understand how the feature works?
- Who is authorized to roll back production without asking anyone?
- Was the threshold for "bad enough to roll back" agreed while everyone was calm, or will it
  be negotiated in a tired chat at 3 a.m.?

If answering takes more than five seconds or two people give different answers, ownership has
a gap.

### Delegation to AI

Use the Blast Radius × Reversibility matrix in
[evaluation-framework.md](evaluation-framework.md):

- **AI decides** — low-stakes, reversible experiments. Keep human sign-off out of the loop
  where it only creates a bottleneck; AI may make non-optimal choices that are good enough
  for the learning goal.
- **AI proposes, human ratifies** — moderate stakes or mixed reversibility. AI expands the
  option space (design alternatives with trade-offs, unexpected edge cases), and a human
  approves. A small amount of steering early is usually cheaper than letting an agent run
  far in the wrong direction.
- **Human decides** — high blast radius or irreversible work. AI can still draft, analyze,
  and check, but cannot own the decision or its consequences.

Draw these lines explicitly with the team. AI can generate options but does not know what
the company is willing to be wrong about, and it cannot bear responsibility.

## AI across the software lifecycle

| Stages | Useful AI work | Human responsibility and failure guardrail |
| --- | --- | --- |
| Plan, Analyze, Design | Research prior assets, enumerate edge cases, generate options with trade-offs, draft specifications | Decide which problem is worth solving and which trade-offs are acceptable. Review documents for substance: AI can make incomplete work look complete and plausible |
| Implement | Write first and subsequent code iterations; support debugging | Orchestrate and direct agents, keep changes scoped, and preserve architecture coherence so parallel work does not contradict itself |
| Test, Deploy | Review code, propose and write test cases, check style, obvious defects, missing tests, and security issues; summarize large diffs for humans | Define what "correct" means before tests are generated; thousands of passing tests can verify the wrong behavior |
| Maintain | Cluster and summarize support tickets, analyze logs and traces, spot code issues and modernization opportunities | Prioritize fixes and validate changes against production reality |

## New bottlenecks: symptoms, root causes, interventions

| Bottleneck | Observable symptoms | Likely root cause | Possible interventions |
| --- | --- | --- | --- |
| **Review capacity** | Review queue and time to first review grow; PRs wait days; review fatigues people | Human review bandwidth does not scale with more AI-generated code | Use AI review plus blocking security and CI checks; tier human approval by risk; assign a named reviewer when work starts; set a WIP limit on the Review stage; require smaller changes and cap review rounds. Do not optimize for token or PR volume |
| **Rework and rollback** | Share of work redone before or after deployment rises | AI was assigned decisions that belong to humans, or implementation began before alignment on what to build and how | Clarify human vs AI decision ownership early; slow early stages enough to align; create durable driving artifacts such as a spec or acceptance criteria before generating tests. Early alignment is cheaper than reactive repair |
| **Analysis paralysis** | Planning drags; many architecture debates with no decision | Team keeps comparing options without a decision rule | Timebox the decision; have AI implement multiple candidate solutions in parallel and select the best; maintain a balance between too much and too little planning |
| **Unclear decision owner** | Teams wait to learn who makes the final call; late or accidental decisions | Ownership and rollback authority were not assigned beforehand | Name the decision owner per stage; pre-agree rollback criteria and authority |
| **Merge overlap and product inconsistency** | Conflicting merges; features that individually work but do not cohere | Nobody holds the full picture; decisions live in silos and private AI chats | Build shared team memory in decision records, docs, logs, and agent context; assign integration ownership; use a driving artifact and clear decomposition |
| **Non-engineering bottleneck** | Design, legal, compliance, marketing, or security approvals delay delivery | Engineering sped up but dependent teams were not informed, prioritized, or staffed; more features create more design, privacy, policy, and launch work | Bring dependent departments in earlier; align priorities; staff and inform them for the increased surface area. Co-location or synchronous time can speed clarification and decisions |

When AI makes implementation much faster, a dependent approval can become the critical path:
a day to build a feature and two weeks for legal review makes legal part of the delivery
bottleneck. More features also create more upstream design work and downstream privacy,
policy, and launch work.

### Revisit WIP limits

The course's Kanban example: a pre-AI limit of five cards on In Progress made sense when
implementation was the constraint. After AI, In Progress sat within its limit while Review
had no cap and accumulated aging cards. A useful intervention is to shift the limit to the
Review column (or wherever work now queues) and adjust AI review delegation as capacity
changes. The point is to constrain the real bottleneck, not preserve a limit that matches an
old one.

For a fuller operating model around review — pre-PR verification, AI review with
verification, risk-tiered human approval, review-round caps, and fast rollback — see
[team-harness-and-review.md](team-harness-and-review.md).

## ACME FinTech baseline

After rolling out AI coding assistants for six months:

| Signal | Before | After | Change |
| --- | ---: | ---: | ---: |
| PRs opened per sprint | 34 | 66 | +94% |
| Features released per sprint | 8 | 9 | +12.5% |
| Time to first review | 4 hours | 12 hours | Worse |
| Rework rate | 8% | 19% | Worse |

The tools raised individual output, but the team workflow did not absorb it. Interventions
such as Review WIP limits, clearer decision ownership, AI-assisted review, shared memory,
and smaller changes increased features released while reducing review wait and rework. Use
this as an illustration of diagnosis and intervention, not as a promise of specific gains.
