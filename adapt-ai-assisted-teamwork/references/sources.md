# Sources and Evidence Notes

Sources used by `adapt-ai-assisted-teamwork`, what each contributes, and how much weight to
give it. No single source here is a controlled validation of the six-factor framework.

## Primary course and framework

- **DeepLearning.AI, [Adapting Teamwork for AI-Assisted Software Development](https://www.deeplearning.ai/courses/adapting-teamwork-for-ai-assisted-software-development)**
  (with Microsoft; instructor Adrián González Sánchez; updated December 16, 2026). Source of
  the four teamwork areas, three team compositions, three collaboration workflows, five
  workflow processes, decision-ownership models, bottleneck catalogue, ACME FinTech case
  study, and six-factor evaluation framework. The matrix rules in
  [evaluation-framework.md](evaluation-framework.md) mirror the course's interactive
  evaluation tool. Treat the framework as a structured heuristic, not a measured law. The
  course's [Optional Glossary](https://www.deeplearning.ai/courses/adapting-teamwork-for-ai-assisted-software-development/lesson/k293hq/%5Boptional%5D-glossary)
  is paraphrased in [glossary.md](glossary.md); its Reversibility wording conflicts with the
  interactive tool, so the glossary records the conflict and this skill follows the
  interactive scale (1 = irreversible, 5 = reversible).

## Team structures and leadership

- **Andrew Ng, [The Batch, Issue 349](https://www.deeplearning.ai/the-batch/issue-349)**
  (April 17, 2026). Practitioner letter on AI-native teams: engineers expanding into product
  and other functions, PMs learning to build, 1:1 PM–engineer bottlenecks, adjacent
  bottlenecks, generalists, and small co-located teams. Editorial observation; focused on
  roughly 2–10 person teams.
- **[Your Work Team Is Now a 'Pod' and Your Co-Workers Are AI Agents](https://www.wsj.com/cio-journal/your-work-team-is-now-a-pod-and-your-co-workers-are-ai-agents-f51994f5)**
  by Isabelle Bousquette, The Wall Street Journal (May 18, 2026; paywalled). Reporting on
  companies using smaller cross-functional human-plus-AI-agent pods. Used for the pod trend
  and its rationale (smaller human teams, fewer handoffs, decision speed); full text is
  paywalled, so the skill relies on the article's published summary and accessible excerpts.
- **Fred Voccola, [How AI-First Pod Structures Are Reshaping Traditional Hierarchies](https://www.forbes.com/councils/forbestechcouncil/2025/12/30/how-ai-first-pod-structures-are-reshaping-traditional-hierarchies)**
  (Forbes Technology Council, December 30, 2025). Contributor opinion post on small
  outcome-owning pods, parallel execution, judgment work, and measurable outcomes. Directional
  practitioner perspective, not independent research; its rhetorical claims are treated with
  caution.
- **Todd Bishop, [Satya Nadella's new metaphor for the AI Age: We are becoming 'managers of infinite minds'](https://www.geekwire.com/2026/satya-nadellas-new-metaphor-for-the-ai-age-we-are-becoming-managers-of-infinite-minds)**
  (GeekWire, January 21–22, 2026). Report on Nadella's Davos remarks about directing fleets of
  AI agents and LinkedIn's merged full-stack builder role. News report of executive views,
  not a tested operating model.
- **Malini Jain Runtasewee and Adrián González Sánchez, [Managing AI Projects: Drive Innovation and Successfully Navigate the Full AI Project Lifecycle](https://www.oreilly.com/library/view/managing-ai-projects/9798341641006)**
  (O'Reilly, May 2026). Broader project-management guide for AI initiatives from ideation to
  production, covering uncertainty, risk, experimentation, and technical/business alignment.
  Listed as further reading from publisher descriptions; not a team-specific framework and
  not reviewed in full here.

## Harness and code-review practice

- **Tanya D'cruz and Adrián González Sánchez, [AI harness for software engineering teams](https://newsletter.agentengineering.co/p/ai-harness-for-software-engineering)**
  (Agentic Engineering, October 15, 2026). Practitioner article on the cognitive attention
  deficit and five harness components: durable driving artifacts, machine-checkable
  guardrails, engineering memory, attention gates, and delegation rules. Also recommends
  starting with the leakiest seam and adds specification ambiguity to the delegation test.
- **Addy Osmani, Morgan Westlee Lunt, and Qing Wang, [How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic)**
  (Claude Code team, October 15, 2026). First-hand account of risk-tiered approval, AI review
  with verification, blocking security and CI checks, review convergence limits, fast
  rollback, shared-context practices, and measuring human review time against reverts and
  incidents. Reports company-specific results; adapt practices rather than treating reported
  outcomes as a guarantee. A related post from the same team, [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification),
  informs the rule that changes must not modify the checks that judge them and that approvals
  apply to a specific commit.

## Verification practices

- **Yuvaraj, [TDD, BDD, ADD, SDD, EDD: Which Do You Actually Need? A Practical Guide for the AI Era](https://dev.to/iamyuvaraj/tdd-bdd-add-sdd-edd-which-do-you-actually-need-a-practical-guide-for-the-ai-era-3n45)**
  (DEV Community, October 29, 2026). Practitioner synthesis of five verification practices:
  TDD for deterministic code, BDD for behavior, ADD/ATDD for pre-code agreement, SDD for
  agent-written code, and EDD for probabilistic AI/LLM output. It emphasizes layering them,
  distinguishing SDD from EDD, and starting EDD with trace error analysis rather than imagined
  failures. This is an opinionated practitioner article, not peer-reviewed research; it notes
  ADD is also used for AI-Driven Development, so [verification-practices.md](verification-practices.md)
  uses ADD/ATDD and treats the practices as verification layers rather than new matrix cells.
  It draws on broader TDD/BDD/eval literature, including Hamel Husain and Shreya Shankar's
  eval guidance; verify tool-specific and numerical claims before relying on them.

## Using these sources

Prefer local evidence over any source's claims. Measure delivery, flow, quality, incident,
and human-attention signals before and after a change, and record assumptions or overrides.
Where sources disagree — for example, a matrix that delegates on two factors versus a harness
rule that also considers specification ambiguity — keep the course framework as the baseline
and apply the extra check as a conservative safety overlay.
