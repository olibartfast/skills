---
name: select-development-methodologies
description: Select and combine Demonstration-Driven, Behavior-Driven, Prompt-Driven, Test-Driven, Specification-Driven (Spec-Driven), Acceptance-Driven (ADD/ATDD), and Eval-Driven Development for a unit of work. Use when choosing a development or verification approach, deciding how TDD, BDD, ADD, SDD, EDD, PDD, and demonstration examples fit together, or reviewing whether a team is applying too much or too little methodology. Use choose-agent-workflow or orchestrate-ai-coding-workflows instead for agent coordination topology, model routing, handoffs, permissions, or run measurement.
---

# Select Development Methodologies

Choose the smallest set of practices that makes the most consequential failure visible and
prevents it. Treat these approaches as complementary layers, not competing methodologies or
team identities. Start from what is being built, who is building it, how success will be
judged, and the cost of being wrong.

For a recommendation only, stop at the recommendation and suggested first slice; do not edit
repositories, install tooling, or launch agents unless asked.

## Boundary

- **This skill owns:** selecting and composing development and verification practices for a
  specific unit of work — primary driver, supporting layers, artifacts, gates, and proportional
  ceremony.
- **`apply-spec-driven-development` owns:** creating and maintaining full spec artifacts once
  SDD is selected.
- **`adapt-ai-assisted-teamwork` owns:** team composition, decision ownership, workflow
  bottlenecks, and review harness redesign.
- **`choose-agent-workflow` owns:** coordination topology for a specific AI task.
- **`orchestrate-ai-coding-workflows` owns:** model routing, handoff packets, permissions, and
  run measurement.
- **`test-cpp-software` owns:** detailed test-suite design for C++; **`design-ai-systems` owns:**
  production AI/ML architecture, including observability and governance for EDD in production.

## Principles

1. **Start from the feared failure, not the acronym.** "How do we know the software does what
   we wanted?" is the shared question. Pick the practice that makes that specific failure
   visible earliest and cheapest.
2. **Separate specifiable from statistical correctness.** If the right output can be stated per
   input, use tests, scenarios, or reference comparisons. If quality can only be judged across
   representative data (LLM output, ML models, perception, calibration, or estimation
   heuristics), use evals with metrics and thresholds, even when the code is deterministic. A
   real product usually needs both, applied to different parts.
3. **Layer intent, implementation, and verification.** Intent can come from a spec, accepted
   criteria, behavioral scenarios, or concrete examples. PDD accelerates implementation but is
   not independent verification. TDD and BDD both shape and verify.
4. **Choose the fewest practices that cover the top risks.** Methodologies are means, not
   badges. Full SDD packets, Gherkin suites, or eval platforms for trivial or low-risk work
   create ceremony without protection.
5. **Keep the judge independent of the generator.** A human-approved spec or acceptance
   criteria, tests the generator may not weaken, and evals validated against human labels
   matter more than an agent saying "tests passed."
6. **Prefer durable artifacts over ephemeral chat.** Specs, acceptance criteria, scenarios,
   tests, examples, traces, and eval sets survive sessions, model swaps, and handoffs; prompts
   in a chat usually do not.

## Workflow

### 1. Classify the unit of work

Evaluate one feature, slice, bug, refactor, prompt/model change, or component at a time.
Gather:

- **Correctness kind:** can the right output be stated per input (specifiable), or is quality
  judged statistically across representative data (LLM output, ML models, perception,
  calibration, or estimation heuristics), or both? Split mixed work before choosing.
- **Author:** human, AI coding agent, or both? Where does generated code live, and what must
  survive across sessions?
- **Agreement:** do stakeholders agree on what "done" means, or must criteria be negotiated?
- **Observable expectation:** is the expected outcome best expressed as tests, user behavior, a
  formal specification, acceptance criteria, a concrete reference example, or dataset metrics and
  thresholds?
- **Risk:** blast radius, reversibility, compliance, performance, safety, and cost of a wrong
  result.
- **Existing evidence:** repository specs, tests, CI, benchmarks, traces, eval sets, or incident
  history already available.

Ask only for missing information that changes the choice. Otherwise state assumptions and make
a provisional recommendation. Do not invent metrics, thresholds, or tool availability.

### 2. Choose a primary practice by failure and work type

| Work type / primary risk | Start with | Add when needed | Durable artifact and gate |
| --- | --- | --- | --- |
| Typo, comment, or trivial mechanical change | **None** | Existing CI and quick review only | No new methodology artifact; verify the diff and CI |
| Behavior-preserving refactor, especially untested or legacy code | **TDD with characterization tests** | Demonstration-Driven golden/reference if behavior is clearer as examples | Passing characterization tests pin existing behavior before the change; suite stays green; add TDD tests for new seams |
| Logic bug or small change with specifiable per-input behavior | **TDD** | Demonstration-Driven example or repro if a concrete input/output is clearest | Failing test or repro first; relevant suite passes; refactor without behavior change |
| Domain behavior or rules shared across roles (auth, billing, workflows) | **BDD** | ADD/ATDD if "done" is disputed; TDD for units | Given/When/Then scenarios in ubiquitous language; automated scenario/acceptance checks |
| Stakeholders disagree on "done" or acceptance criteria are implicit | **ADD/ATDD** | BDD scenarios; Demonstration-Driven concrete cases | Acceptance criteria written and agreed before code; sign-off plus acceptance tests |
| New feature or app built by a coding agent across sessions or handoffs | **SDD** | ADD/BDD for criteria and behavior; TDD; Demonstration-Driven reference cases | Human-approved living spec, task plan, and convergence check against actual code |
| Expected result is clearer as a concrete demonstration or reference than prose/tests | **Demonstration-Driven Development** | TDD to generalize edge cases; ADD/BDD if behavior or acceptance must be agreed; SDD only when agent-scale constraints justify it | Executable example, golden/reference output, mockup contract, or reference implementation with checked tolerance |
| Unclear problem or cheap reversible prototype | **PDD** | Convert to ADD/DemoDD/SDD and TDD/EDD before production use | Prompt/log and throwaway code with explicit exit criteria; never the sole source of truth |
| Quality judged statistically across representative data (LLM/ML output, classifiers, on-device ML, perception/calibration/estimation heuristics, prompt/model/retrieval change) | **EDD** | TDD/BDD/SDD for specifiable surrounding code; ADD for product acceptance | Traces, failure taxonomy, versioned evals with metrics and thresholds, regression reruns; on-device latency/RAM/thermal/battery checks |
| Real product spanning specifiable code and statistical quality | **Split and layer** | All relevant practices at their proper layer | Spec + criteria + tests/examples for specifiable code; traces + evals for statistical quality |
| Large regulated or hard-to-reverse feature | **SDD + ADD/ATDD** | BDD, TDD, Demonstration-Driven cases, EDD for statistical parts | Spec, acceptance criteria, independent checks, and traceability evidence |

Acronym caution: Demonstration-Driven Development is sometimes abbreviated "DDD", but DDD
normally means **Domain-Driven Design**. Spell the practice out, or use a local shorthand such
as "DemoDD" only after defining it. Write **ADD/ATDD** for Acceptance-Driven Development
because "ADD" also means AI-Driven Development elsewhere, and state whether **SDD** means
Specification-Driven/Spec-Driven Development.

For detailed definitions, mechanics, strengths, limitations, and acronym collisions, read
[references/methodology-comparison.md](references/methodology-comparison.md).

### 3. Layer the selected practices

Use intent practices to define the target, implementation practices to build it, and
verification practices to prove it:

| Layer | Practices that fit | What it answers | Typical artifacts |
| --- | --- | --- | --- |
| Intent and agreement | SDD, ADD/ATDD, BDD discovery, Demonstration-Driven examples | What are we building, what does "done" mean, and what does a correct outcome look like? | Spec, acceptance criteria, scenarios, concrete reference examples |
| Implementation | PDD, coding agents, TDD loop | How do we build and design the change quickly without losing the contract? | Prompts, generated code, red-green-refactor iterations, reviewed diffs |
| Verification | TDD, BDD, Demonstration-Driven checks, SDD convergence, EDD | Does the code, behavior, reference outcome, spec conformance, or statistical quality actually meet the target? | Automated tests, scenario checks, golden/reference comparisons, convergence report, traces and evals with metrics and thresholds |

Key distinctions that prevent layer confusion:

- **SDD vs EDD:** SDD verifies that an agent built what was specified; EDD verifies that
  statistical quality is good across representative data. Building an AI feature with an agent
  can require both: SDD for the code, EDD for the model output or statistical component.
- **TDD vs BDD vs Demonstration-Driven:** TDD drives specifiable code through failing tests;
  for a behavior-preserving refactor, start from passing characterization tests instead. BDD
  expresses observable behavior in shared language across roles; Demonstration-Driven
  Development anchors implementation and validation to concrete executable examples or
  reference outputs. Use TDD to generalize beyond the example and ensure edge cases are
  covered.
- **ADD/ATDD vs BDD:** ADD/ATDD establishes shared acceptance and sign-off before code; BDD
  describes behavior in Given/When/Then and a ubiquitous language. They can share one set of
  criteria and scenarios.
- **PDD vs SDD:** PDD is a fast natural-language interface to a generator; prompts are
  ambiguous, inconsistent, and easy to lose. SDD moves intent into a durable reviewed artifact.
  Use PDD to accelerate work, not as the durable source of truth or independent verification.
- **DemoDD vs EDD:** Demonstration-Driven comparisons check a concrete expected output or
  reference, including deterministic numerical tolerances. EDD judges quality across a
  representative dataset with evals, metrics, distributions, and thresholds. EDD applies even
  when the code is deterministic if correctness is statistical; never assume exact match for
  valid LLM variation or dataset-level quality.

See layering patterns, worked examples, and the selection worksheet in
[references/selection-and-composition.md](references/selection-and-composition.md).

### 4. Operationalize the smallest workable stack

For each selected practice, name:

- the **artifact** and where it lives (spec file, acceptance list, scenario file, test,
  reference fixture, trace set, eval set);
- the **owner** for authoring, approval, and maintenance;
- the **gate or command** that proves it and when it runs (before code, pre-PR, CI, pre-merge,
  pre-release);
- the **failure response** (stop, fix, replan, revert, or escalate);
- the **independence rule** — for example, a human approves the spec and acceptance criteria,
  tests/evals live outside the agent's editable scope or are reviewed, and a human runs or
  verifies the claimed checks.

Use the worksheet in
[references/selection-and-composition.md](references/selection-and-composition.md) to record
the choice, supporting layers, explicit non-adoption, and revisit trigger. Record assumptions
and local evidence; do not present a recommendation as a measured guarantee.

### 5. Check proportionality and return the recommendation

Before finalizing, ask:

- Does each artifact change a decision or catch a realistic failure? If not, remove it.
- Is the ceremony proportional to blast radius and reversibility? A typo needs no packet; a
  regulated or hard-to-reverse feature may justify full SDD plus ADD/BDD/TDD.
- Is any practice being used outside its domain — exact-match tests for statistical quality,
  EDD where correctness is fully specifiable per input, PDD as the only truth, or BDD Gherkin
  with no collaboration?
- Is there an explicit first slice and a condition for adding or removing layers?

A complete recommendation is concise:

1. **Recommended stack:** primary practice and supporting layers, including what to leave out.
2. **Fit rationale:** correctness kind (specifiable vs. statistical), author, agreement, risk,
   and top failure mode.
3. **Artifact and gate map:** what is created, who owns it, and how it proves the result.
4. **First step:** the smallest concrete action for this week or this slice.
5. **Revisit trigger:** observable evidence that justifies adding or removing a practice.

Example — improve a deterministic fisheye calibration heuristic:

- **Recommended stack:** EDD for dataset metrics and thresholds, plus TDD for parsing and
  geometry helpers. Leave out SDD, BDD, ADD, and PDD.
- **Fit rationale:** quality is statistical over calibration data even though the code is
  deterministic; the main risk is silent accuracy regression.
- **Artifact and gate:** versioned calibration dataset with a reprojection-error threshold in
  CI, plus unit tests for specifiable helper logic.
- **First step:** capture a representative dataset, record the current metric, and add one
  regression eval.
- **Revisit trigger:** add BDD/ADD if user-visible acceptance is disputed; add SDD if an agent
  must evolve the pipeline across sessions.

If the user asks only for a choice, stop at the recommendation. Do not edit files, install
tools, or execute the workflow unless separately authorized.

## Anti-patterns

- Treating TDD, BDD, ADD, SDD, EDD, PDD, and Demonstration-Driven Development as competing
  religions or maturity badges instead of complementary layers.
- Using ambiguous acronyms without expansion, especially "DDD" for Demonstration-Driven
  Development or "ADD" for Acceptance-Driven Development.
- Writing prompts as the sole source of truth and expecting chat intent to survive sessions,
  model swaps, or handoffs.
- Using exact-match assertions for statistical quality or LLM output, or using EDD to excuse
  missing tests for specifiable code.
- Building evals before observing traces and doing error analysis, or writing evals for
  failures you imagined.
- Buying an eval platform before reading traces; chasing 100% eval pass rates; using vague
  1–5 ratings where binary checks fit; changing several variables at once.
- TDD theater: writing tests after the code that mirror the implementation to justify it.
  Trusting an agent's "tests passed" without running the suite and checking coverage.
- Refactoring without passing characterization tests, or expecting a behavior-preserving
  refactor to start from a new failing test.
- Spec rot: a spec that is never converged against shipped code, or a heavyweight spec process
  for a trivial change.
- BDD as merely renaming tests or adding Gherkin without the discovery conversation.
- Acceptance criteria written after implementation or signed off without the people who own
  "done".
- Demonstration examples that cover only the happy path, hide edge cases, or become brittle
  snapshots that no one maintains.
- Applying the same stack to every change regardless of risk, reversibility, or whether
  correctness is specifiable per input or statistical across data.

## References

Use the table above as the only routing table; load reference files only when needed:

- [references/methodology-comparison.md](references/methodology-comparison.md) — load when
  detailed definitions, mechanics, examples, strengths/limitations, or acronym disambiguation
  are needed.
- [references/selection-and-composition.md](references/selection-and-composition.md) — load
  when layering patterns, worked examples, an adoption sequence, or the selection worksheet
  are needed.
- [references/sources.md](references/sources.md) — load for provenance, citations,
  attributions, and evidence caveats.

Do not load all references by default; for a direct recommendation, the workflow and table in
this file are usually sufficient. Provenance and source caveats live in
[references/sources.md](references/sources.md).
