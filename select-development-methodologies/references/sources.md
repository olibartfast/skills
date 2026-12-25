# Sources and Evidence Notes

Sources used by `select-development-methodologies`, what each contributes, and how much weight
to give it. No source here is a controlled validation that one methodology stack outperforms
another.

## Supplied comparison notes

- **Seven-method comparison supplied with the skill request (unpublished notes).** Covers
  Demonstration-Driven Development, Behavior-Driven Development (BDD), Prompt-Driven
  Development (PDD), Test-Driven Development (TDD), and Specification-Driven Development
  (SDD): starting points, main questions, primary artifacts, short examples, strengths,
  weaknesses, a layered relationship table, a GPU-kernel workflow example, and a statement of
  which practice fits which concern. The skill turns these notes into a selection workflow
  rather than copying them verbatim.
  - Caveats: Demonstration-Driven Development is presented as an approach based on concrete
    examples, not as a standardized methodology equivalent to TDD or BDD. The notes abbreviate
    it "DDD", which collides with **Domain-Driven Design**; the skill spells the name out and
    uses "DemoDD" only as a defined shorthand. Prompt-Driven Development is also less
    standardized and is treated as an implementation interface rather than verification.
  - The notes do not cover ADD/ATDD or EDD; those come from the DEV article below.

## DEV Community practitioner guide

- **Yuvaraj, [TDD, BDD, ADD, SDD, EDD: Which Do You Actually Need? A Practical Guide for the AI Era](https://dev.to/iamyuvaraj/tdd-bdd-add-sdd-edd-which-do-you-actually-need-a-practical-guide-for-the-ai-era-3n45)**
  (DEV Community, published October 29, 2026; ~16 minute read). Practitioner synthesis of five
  practices as complementary layers: TDD verifies code, BDD behavior, ADD/ATDD agreement, SDD
  the work of an AI coding agent, and EDD the AI output shipped as product. Contributions used
  by this skill:
  - the "code is cheap, verification is expensive" framing and the family tree;
  - TDD red-green-refactor and the interface-design benefit;
  - BDD discovery/formulation/automation, Gherkin, "should" template, story shape, ubiquitous
    language, and deterministic-system scope;
  - ADD/ATDD acceptance criteria written and agreed before implementation;
  - SDD flows for GitHub Spec Kit and OpenSpec, the convergence step, and keeping intent
    outside the model;
  - EDD: probabilistic output, traces, error analysis before eval suites (with the error
    analysis details and caveats corrected against Husain and Shankar's FAQ below), product
    evals vs model benchmarks, binary checks, one variable at a time, golden datasets growing
    from error analysis, 100%-pass-rate warning, platform-before-practice warning, and
    on-device latency/memory/thermal/battery concerns;
  - the SDD vs EDD split and the layer/case-study tables, including the photo organizer and
    mobile on-device ML examples.

  **Evidence caveats:** this is an opinionated practitioner article, not peer-reviewed
  research. Tool names, command spellings, repository star counts (for example, GitHub Spec
  Kit and OpenSpec figures described "as of October 2026"), and product capabilities change
  quickly and were not independently verified here. Numbers such as "60–80% of development
  time goes to error analysis and evaluation" are attributed by the article to Hamel Husain
  and Shreya Shankar; treat them as reported practitioner observations, not universal
  guarantees. The article itself notes that "ADD" is also used for AI-Driven Development, so
  this skill writes ADD/ATDD and spells out Acceptance-Driven Development. The article
  mis-titles Beck's "Canon TDD" as "The Canonical TDD Post" and lists SpecFlow after its
  retirement (see below). Its summary of the SDD/EDD distinction was rewritten in this skill's
  own words rather than reproduced. Evidence about practices should be confirmed against local
  outcomes, not accepted because an article or tool claims it.

## Key underlying references cited by the article

The article's reference list points to primary and further-reading material; this section adds
follow-up links and corrections. The skill did not independently review every source in full;
the descriptions below reflect what the article attributes to them unless noted.

- **Martin Fowler, [Test Driven Development](https://martinfowler.com/bliki/TestDrivenDevelopment.html)**
  (updated December 2023) and **Kent Beck, [Canon TDD](https://tidyfirst.substack.com/p/canon-tdd)**
  plus *Test-Driven Development: By Example* (Addison-Wesley, 2002). Sources for red-green-
  refactor, self-testing code, and interface-first design. Beck's "Canon TDD" starts with a
  list of test scenarios and treats refactoring as optional; the required red-green-refactor
  framing comes from other TDD literature and the DEV article. For behavior-preserving
  refactors, the skill adds characterization tests, which is standard refactoring practice
  rather than a claim from these TDD sources.
- **Dan North, [Introducing BDD](https://dannorth.net/blog/introducing-bdd/)** (2006) and
  **Cucumber, [BDD documentation](https://cucumber.io/docs/bdd/)**. Sources for behavior over
  test, the "should" template, Given/When/Then, ubiquitous language, and the
  discovery/formulation/automation structure. Tool status changed after the article: Tricentis
  retired SpecFlow at the end of 2024, and community successor
  [Reqnroll](https://reqnroll.net/) is the active .NET successor.
- **GitHub, [Spec Kit](https://github.com/github/spec-kit)** and
  [Spec Kit documentation](https://github.github.com/spec-kit/); **Fission-AI,
  [OpenSpec](https://github.com/Fission-AI/OpenSpec)** and <https://openspec.dev/>. Sources for
  the SDD workflows and command examples. Tool behavior and command names must be checked
  against current documentation.
- **Hamel Husain and Shreya Shankar, [AI Evals: Everything You Need to Know](https://hamel.dev/blog/posts/evals-faq/)**
  (published September 2026; updated November 2026) and **Hamel Husain, [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/)**.
  Cited for the error-analysis-first loop, LLM-as-judge calibration, the caution against
  building evals for imagined failures, and the warning about 100% pass rates. Important
  nuance: the FAQ answers **"Generally no"** to "Should I practice eval-driven development?"
  when that means writing evaluators before implementing features — failure modes are too
  varied to anticipate; it recommends error analysis first and allows early evals for known
  hard constraints. This skill keeps the EDD label for evaluating statistical quality while
  following the FAQ's trace-first substance. On trace counts, the FAQ recommends annotating at
  least 30 traces by hand before agent help, building a working pool of roughly 100 diverse
  traces, and continuing until theoretical saturation (new reviews stop revealing failure
  modes); it does not prescribe a fixed 30–100 range.
- **Boming Xia et al., [Evaluation-Driven Development and Operations of LLM Agents: A Process Model and Reference Architecture](https://arxiv.org/abs/2411.13768)**
  (arXiv:2411.13768). Academic process model for EDD of LLM agents; cited as further reading,
  not as proof of efficacy for every team.
- **Gergely Orosz and Hamel Husain, [A Pragmatic Guide to LLM Evals for Devs](https://newsletter.pragmaticengineer.com/p/evals)**
  (The Pragmatic Engineer, December 2025). Industry perspective on evals as an engineering
  discipline.
- **Exploding Gradients, [RAGAS](https://github.com/explodinggradients/ragas)**. Example
  open-source evaluation tooling for RAG; tool choice is implementation-specific.

## Using these sources

- Prefer local evidence over labels: what failure did the practice catch, what decision did
  the artifact change, and what did it cost in time and attention?
- Do not infer that every project needs all seven practices. The sources agree on layering
  and on matching verification to the type of failure; they do not claim that more ceremony is
  always better. The EDD literature focuses on LLM/ML product output; applying dataset-based
  evals to deterministic perception, calibration, or estimation heuristics is a generalization
  based on the same statistical-correctness logic, not something those sources specifically
  studied.
- Treat tool recommendations, command names, star counts, platform matrices, and percentages
  as dated pointers. Verify them before relying on them.
- When the supplied comparison and the DEV article differ, the skill keeps both: the comparison
  supplies Demonstration-Driven and Prompt-Driven Development; the article supplies ADD/ATDD,
  EDD, and the verification-first framing. Acronym collisions are resolved explicitly in
  [methodology-comparison.md](methodology-comparison.md).
