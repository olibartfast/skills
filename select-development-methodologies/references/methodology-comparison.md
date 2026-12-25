# Methodology Comparison

Reference for `select-development-methodologies`. It covers seven labels —
**Demonstration-Driven**, **Behavior-Driven**, **Prompt-Driven**, **Test-Driven**,
**Specification-Driven**, **Acceptance-Driven / ATDD**, and **Eval-Driven Development** — as
they appear in practitioner synthesis and the [DEV Community guide](https://dev.to/iamyuvaraj/tdd-bdd-add-sdd-edd-which-do-you-actually-need-a-practical-guide-for-the-ai-era-3n45)
(October 29, 2026). Provenance and evidence caveats are recorded in
[sources.md](sources.md).

They are not seven interchangeable processes: some define intent, some accelerate
implementation, and some verify different kinds of results. Several also have overlapping
acronyms. Demonstration-Driven and Prompt-Driven Development are less standardized than TDD and
BDD; use this reference as a decision aid, not as proof that every label is an established
methodology.

## Quick comparison

| Approach | Starting point | Main question | Primary artifact | What it verifies |
| --- | --- | --- | --- | --- |
| **Demonstration-Driven Development** | Concrete demonstrations, examples, or a reference implementation | Can we demonstrate the expected behavior or output? | Executable examples, golden/reference outputs, fixture or reference implementation with tolerance | Concrete expected outcomes against a reference |
| **Behavior-Driven Development (BDD)** | User or domain behavior | How should the system behave? | Given/When/Then scenarios in shared language, automated as executable checks | Observable behavior with per-input expectations and shared understanding |
| **Prompt-Driven Development (PDD)** | Natural-language prompts to an LLM or coding assistant | What should the AI build? | Prompts, conversation context, and generated code | Nothing independently; it accelerates implementation and requires review/verification |
| **Test-Driven Development (TDD)** | Failing automated test for new or changed behavior; passing characterization tests for a behavior-preserving refactor | What must the code satisfy? | Tests and red-green-refactor iterations | Specifiable code correctness, interfaces, and regression safety |
| **Specification-Driven / Spec-Driven Development (SDD)** | Structured, reviewed specification as source of truth | What exactly are we building, and did the agent build it? | Living spec, plan, tasks, and convergence evidence | Agent-written work against the specification, end to end |
| **Acceptance-Driven / Acceptance Test-Driven Development (ADD/ATDD)** | Shared agreement on "done" | What acceptance criteria must be satisfied for sign-off? | Acceptance criteria written and agreed before code | Agreement among developers, testers, and business stakeholders |
| **Eval-Driven Development (EDD)** | Real traces and observed failures | Is output whose quality is statistical actually good across representative data? | Traces, failure taxonomy, versioned eval sets, rubrics, metrics, thresholds | Quality of LLM/ML output, classifiers, perception/estimation/calibration heuristics, and other statistical components |

A simpler grouping, useful when explaining the landscape:

| Category | Practices | Goal |
| --- | --- | --- |
| Intent-driven | ADD/ATDD, BDD discovery, SDD, Demonstration-Driven examples | Define what to build and what "done" means |
| Implementation-driven | PDD, TDD loop, coding agents | Build the software and shape its design |
| Verification-driven | TDD, BDD, Demonstration-Driven checks, SDD convergence, EDD | Prove the code, behavior, conformance, or AI quality is acceptable |

The categories overlap: TDD and BDD shape design and agreement as well as verifying results,
and BDD discovery is intent work. Do not force a practice into only one bucket.

## Acronyms and disambiguation

| Acronym | Expansion in this skill | Collision or caution |
| --- | --- | --- |
| **DemoDD** (spelled out in prose) | Demonstration-Driven Development | Some sources abbreviate it "DDD", but **DDD** conventionally means **Domain-Driven Design**, a software-design discipline centered on the application domain. Demonstration-Driven Development is not as standardized as TDD or BDD. Spell it out; use "DemoDD" only as an explicitly defined local shorthand. |
| **BDD** | Behavior-Driven Development (also spelled Behaviour-Driven) | Distinct from Domain-Driven Design; BDD is about collaborative behavior examples and Gherkin-style scenarios. |
| **PDD** | Prompt-Driven Development | Often used informally for prompt-first AI coding or "vibe coding"; it is an implementation interface, not a verification guarantee. |
| **TDD** | Test-Driven Development | Stable meaning: red-green-refactor with tests written before production code. |
| **SDD** | Specification-Driven / Spec-Driven Development | Same idea under two names. Existing repository skills use "spec-driven development". |
| **ADD / ATDD** | Acceptance-Driven Development / Acceptance Test-Driven Development | The DEV article uses **ADD** for Acceptance-Driven Development, usually written **ATDD**. Elsewhere **ADD** also means **AI-Driven Development**. Write **ADD/ATDD** or spell out Acceptance-Driven Development. |
| **EDD** | Eval-Driven Development | Also called Evaluation-Driven Development; the terms are used for the same trace-and-eval practice. Not the same as SDD. |
| **DDD** | Domain-Driven Design | Do not use it for Demonstration-Driven Development in this repository unless clearly redefined. |

## Demonstration-Driven Development

Development is driven by concrete demonstrations of the expected functionality or output.
Instead of describing a feature only in prose, show the desired input/output, interaction,
mockup, or reference behavior.

Example:

```python
input = [1, 2, 3, 4]
expected_output = [2, 4, 6, 8]

assert double_values(input) == expected_output
```

The demonstration becomes a reference for both implementation and validation. In engineering
work it often takes the form of a golden input/output fixture, a reference implementation to
compare against (for example, a PyTorch result for a custom kernel), a snapshot, or a concrete
reproduction of a bug.

**Strengths:** makes requirements tangible, reduces ambiguity, gives agents a concrete target,
and works well when showing is clearer than describing.

**Limitations and failure modes:** examples can be incomplete and hide edge cases; a single
happy-path demo can be mistaken for a complete specification; snapshots become brittle if they
capture incidental details; a reference implementation may share the same bug or be too slow
or expensive for frequent checks. Pair demonstrations with TDD for edge cases and with
BDD/ADD when behavior or acceptance must be agreed across roles.

**Good fit:** UI or visual matching, numerical kernels with reference tolerances, parsers and
formatters, rendering, regression repros, and style/interface work where a concrete example
communicates intent better than prose.

**Poor fit:** quality that can only be judged statistically across representative data — use
EDD instead — or broad requirements with many unresolved edge cases where demonstration alone
would imply false completeness.

## Behavior-Driven Development (BDD)

BDD focuses on the behavior of a system from the perspective of users or stakeholders. It
commonly uses Gherkin:

```gherkin
Feature: User authentication

  Scenario: Successful login
    Given a registered user
    When they enter valid credentials
    Then they should access their dashboard
```

Typical workflow:

1. **Discovery:** structured conversations around real-world examples.
2. **Formulation:** write examples in a human-readable, executable format, usually Gherkin.
3. **Automation:** wire the examples to the running system as checks.

Mechanics from the DEV article:

- Test names are sentences describing behavior, not implementation details.
- The "should" template — *the class should do something* — invites challenge to stale
  assumptions.
- The story shape — *As a [role], I want [capability], so that [value]* — forces the value to
  be stated.
- A **ubiquitous language** (borrowed from Domain-Driven Design) keeps the same terms in
  requirements, scenarios, tests, and code.

**Strengths:** bridges developers, testers, and business stakeholders; exposes ambiguous
domain rules; creates readable regression checks in deterministic systems.

**Limitations and failure modes:** Gherkin without the discovery conversation is just test
renaming; step-definition maintenance can become heavy; scenarios may omit non-functional and
edge behavior; it is not a way to verify statistical output quality. Tool examples include
Cucumber, Behave, pytest-bdd, Jest with Testing Library, and Reqnroll (the community successor
to SpecFlow, which Tricentis retired at the end of 2024); tool availability is local and
time-sensitive.

**Good fit:** authentication, billing, payments, workflow rules, and any behavior with
multiple roles or domain vocabulary. BDD is for behavior with per-input expectations: a login
redirect is either correct or it is not.

## Prompt-Driven Development (PDD)

PDD uses natural-language prompts as the primary mechanism for directing development,
especially with LLM-based coding assistants.

Example prompt:

```text
Implement a CUDA kernel for matrix multiplication.

Requirements:
- Support FP32 inputs.
- Use shared memory.
- Minimize global memory accesses.
- Include correctness tests.
- Benchmark against PyTorch.
```

Typical workflow: describe the task → generate code with an LLM → review the implementation
→ iterate through additional prompts → validate the result.

**Strengths:** accelerates implementation, lowers the barrier to experimentation, and makes
broad or ambiguous exploration cheap. An agent can draft alternatives, tests, or documentation
quickly.

**Limitations and failure modes:** prompts are ambiguous, inconsistent, hard to review, and
easy to lose when a chat ends; the model may not hold many requirements across a long session;
generated code and generated tests can share the same misunderstanding; "tests passed" only
means the existing tests passed. A prompt is not a durable specification, and PDD is not
independent verification.

**Good fit:** exploratory prototypes, brainstorming, generating candidates for review, and
accelerating implementation when a separate spec, acceptance criteria, tests, or evals anchor
the work.

**Poor fit:** sole source of truth for consequential or long-lived work, or unverified
production changes. Save useful intent in a durable artifact and verify independently.

## Test-Driven Development (TDD)

TDD follows the red-green-refactor cycle:

1. **Red:** write a test that fails for the right reason.
2. **Green:** implement the minimum code required to pass.
3. **Refactor:** improve the design without breaking tests.
4. Repeat.

Example:

```python
def test_vector_add():
    assert vector_add([1, 2], [3, 4]) == [4, 6]
```

Then implement `vector_add()`.

Two benefits highlighted in the DEV article (drawing on Martin Fowler): the code becomes
self-testing, and thinking about the test forces you to design the interface and usage before
the implementation. Kent Beck's [Canon TDD](https://tidyfirst.substack.com/p/canon-tdd)
presents a list of test scenarios to implement and treats refactoring as an optional
follow-on; other formulations emphasize red-green-refactor and warn that neglected refactoring
lets tests stay green while the design degrades. For a **behavior-preserving refactor**, the
sequence differs: establish passing characterization tests first, keep them green, and use
TDD's failing-test loop only for new or changed behavior.

**Strengths:** continuous verification, executable intent, modular/testable design, strong
regression safety for specifiable code; works for human- and agent-written code.

**Limitations and failure modes:** tests can encode the wrong behavior if "correct" was never
defined; TDD theater writes tests after the code that mirror implementation; generated tests
may be weakened by the same agent that wrote the code; exact assertions do not establish
statistical quality across representative data.

**Good fit:** specifiable logic, bug fixes with a reproducible failure, APIs, parsers, data
transformations, unit and integration behavior, behavior-preserving refactors with
characterization tests, and agent-written code with per-input expectations. It is the default
verification backbone for code whose correctness can be stated per input.

## Specification-Driven / Spec-Driven Development (SDD)

SDD starts with a structured, human-approved specification that defines what the system must
do and its constraints. The specification is the source of truth; the coding agent implements
it and then checks convergence back to it.

Example specification fragment:

```yaml
component: vector_add

inputs:
  a: float32[]
  b: float32[]

constraints:
  - same_dimensions
  - same_device

output:
  type: float32[]
  shape: same_as_inputs

performance:
  target: GPU
  benchmark: required
```

Typical workflow: define the specification → review and validate requirements → derive
implementation tasks and tests → generate or implement code → verify conformance to the
specification.

The DEV article describes two tool flows:

- **GitHub Spec Kit:** constitution (project principles) → specify (what and why) → plan
  (stack and constraints) → tasks (ordered work) → implement → converge (does the code match
  the spec end to end?). The **converge** step is the key check that prevents the spec from
  becoming stale.
- **OpenSpec:** explore → propose (agent writes the spec; no code yet) → apply (agent writes
  code strictly following the spec) → archive (fold the change into the main spec). Changes
  are plain Markdown folders such as `proposal.md`, `specs/`, `design.md`, and `tasks.md`.
  Command spellings vary by tool and version.

**Strengths:** keeps intent outside the model across sessions, model swaps, context limits,
and team changes; improves traceability and reviewability; reduces the risk that an agent
writes both code and convenient tests that miss the requirement. Especially useful for
multi-phase features, architecture constraints, performance targets, and regulated work.

**Limitations and failure modes:** spec rot if convergence is not rerun; overkill and
bureaucracy for trivial reversible probes; a spec can be wrong or incomplete and must stay
living; SDD does not verify statistical output quality produced by the feature. Tool command
names, repository stars, and workflows change frequently; follow current tool documentation
rather than copying dated specifics.

**Relationship to the rest of the stack:** use ADD/ATDD to agree on "done", BDD/TDD for
behavior and code checks, Demonstration-Driven examples for concrete reference outputs, and
EDD for AI/LLM output. In this repository, skill `apply-spec-driven-development` owns the
artifact structure once SDD is chosen.

## Acceptance-Driven Development (ADD / ATDD)

Acceptance-Driven Development — usually written **Acceptance Test-Driven Development
(ATDD)** — focuses on a shared definition of "done". Before code is written, developers,
testers, and the business stakeholder agree on acceptance criteria in natural language, end
to end.

Example from the DEV article:

> **Story:** As a user, I want to reset my password, so that a compromised account is less
> dangerous.
>
> **Acceptance criteria:**
>
> - A reset link expires after 30 minutes.
> - A reset link can only be used once.
> - A user with 2FA must re-verify their identity after a reset.
> - The account is logged out everywhere after a reset.

The criteria are written before implementation, reviewed by people whose work depends on the
feature, and become the tests the finished feature must pass.

- **Developer:** knows the exact shape of "done" before starting.
- **Tester:** designs verification while changes are still cheap.
- **Business person:** signs off in language they actually read.

**Strengths:** surfaces disagreement early, creates shared accountability, prevents building
the wrong thing, and gives BDD/TDD a clear target. It sits above BDD and TDD in the
agreement → behavior → unit layers.

**Limitations and failure modes:** sign-off theater — criteria written after code or approved
without the real owner; overly detailed criteria that block learning in reversible
experiments; confusing ADD with AI-Driven Development. Keep criteria observable and
proportionate to risk.

**Good fit:** features with multiple stakeholders, regulated or customer-facing behavior, and
situations where "done" is ambiguous or disputed. For a low-stakes reversible experiment,
agreeing on a lightweight exit criterion may be enough.

## Eval-Driven Development (EDD)

EDD exists because some quality is **statistical rather than per-input specifiable**. LLM
output is probabilistic: `assert response == "Your order has shipped."` fails on valid
variation. But deterministic systems — fixed-weight classifiers, on-device ML, perception or
calibration heuristics, estimation pipelines — also have quality that can only be judged
across representative data. EDD replaces exact-output assertions with evaluations over
representative examples and distributions, using explicit metrics and thresholds.

Key vocabulary from the DEV article:

- **Eval:** a test that measures whether an AI system does what you want, returning a score or
  pass/fail over real or representative examples.
- **Product evals vs model benchmarks:** benchmarks such as MMLU, GPQA, or Terminal-Bench
  describe a model on generic tasks; they say little about your order-cancellation agent.
  Product evals measure your product against your users' actual needs.
- **Trace:** the complete record of one session — messages, tool calls, retrieval context,
  and outputs. Traces are the raw material for finding real failures.

The loop, in order:

```text
1. Run the system and collect traces.
2. Error analysis: read real traces (start with at least ~30 by hand; build
   toward ~100+ diverse traces with agent help, stopping when new failure
   modes stop appearing), record failures, and group them into a failure taxonomy.
3. Build an eval for each failure that matters:
   cheap deterministic checks first (schema, regex, required tool call),
   LLM-as-judge later for judgment calls, validated against human labels.
4. Fix one variable at a time, rerun evals, check for regressions.
5. Repeat with new traces and newly observed failures.
```

Important practices from the article and underlying sources:

- **Error analysis before eval suites.** Start from observed failures, not imagined ones.
  Hamel Husain and Shreya Shankar's [FAQ](https://hamel.dev/blog/posts/evals-faq/) answers
  "Generally no" to "Should I practice eval-driven development?" in the sense of writing
  evaluators before implementing features: LLM failure modes are too varied to anticipate.
  This skill uses their error-analysis-first substance and keeps EDD as a label for evaluating
  statistical quality. A golden dataset is valuable when it grows out of error analysis as a
  versioned set of representative examples and expected quality.
- **Known boundaries are an exception.** A hard constraint such as "must never mention
  competitor X" can be encoded before launch because success is already known.
- **Prefer binary checks over Likert ratings.** Pass/fail per failure mode is easier to act on
  and less fuzzy than 1–5 scores.
- **Validate LLM-as-judge.** If using a model as judge, calibrate it against human labels
  before trusting it.
- **Change one variable at a time** — prompt, model, retrieval configuration — then measure.
- **Beware a 100% pass rate.** It often signals soft or leaked evals; teams getting value
  often operate in a meaningful band and ratchet thresholds deliberately.
- **Tools are support, not practice.** The article names LangSmith, Braintrust, RAGAS, Arize
  Phoenix, and Weights & Biases Weave. Do not buy an eval platform before reading traces.
- **On-device ML adds hardware quality dimensions.** Include precision/recall plus real-device
  latency (not simulator-only), peak and steady-state RAM, thermal behavior, and battery
  impact across low-end, mid-range, and flagship devices. Platform examples in the article
  include Core ML/Xcode Instruments on iOS, TensorFlow Lite/MediaPipe/ExecuTorch with Android
  Profiler or Firebase Test Lab on Android, and ONNX Runtime/ExecuTorch with real-device or
  host-side harnesses for React Native or Flutter.

**Strengths:** measures quality that per-input deterministic tests cannot; makes
prompt/model/retrieval or heuristic changes comparable across data; turns production failures
into regression protection; scalable across frequent changes.

**Limitations and failure modes:** writing evals for imagined failures; platform before
practice; judge bias and calibration drift; eval leakage or overfitting; cost and maintenance
of traces/evals; exact-assert thinking. Not appropriate where correctness is fully specifiable
per input and tests or reference checks suffice, or as a substitute for unit tests in the
surrounding app.

**Good fit:** chatbots, RAG systems, agents, summarizers, classifiers, perception or
calibration/estimation heuristics, on-device ML features, and any change to a prompt, model,
or retrieval setup where quality is judged across datasets. Applies even when inference is
deterministic if quality is statistical over data.

**Poor fit:** code whose correctness can be fully stated per input, and week one before any
traces or representative data exist unless bootstrapping error analysis on synthetic data is
explicit. EDD is not a replacement for TDD/BDD/SDD checks on specifiable code.

## SDD vs EDD: complementary, not interchangeable

This is the most common confusion in the AI era.

- **SDD** is for people using coding agents to develop software: verifies that the generated
  code satisfies a durable specification.
- **EDD** is for teams whose feature quality is statistical: verifies that output quality meets
  criteria across representative data.

| Dimension | SDD | EDD |
| --- | --- | --- |
| Primary user | App developers using AI coding agents | Teams building statistical-quality features (LLM/ML, perception, estimation) |
| What is verified | Does generated code satisfy the specification? | Does output meet quality criteria across representative data? |
| Check type | Per-input checks — tests, scenarios, UI assertions, convergence | Statistical checks — eval sets, metrics, thresholds, LLM-as-judge, regression reruns |
| Artifact format | Spec, plan, scenarios, validation evidence | Traces, taxonomy, rubrics, golden inputs/outputs, thresholds |
| Failing signal | Spec or per-input test fails | Eval score or pass rate below threshold |
| Done means | Component meets spec contract | Output quality is consistently acceptable on representative cases |

Put plainly: **SDD checks that agent-built code matches the specified contract; EDD checks
that statistical quality is acceptable on representative data.** Use both when an agent builds
an AI feature: SDD for the app code and spec, EDD for the model output or statistical
component. Do not use EDD to excuse missing tests for specifiable code, or SDD to claim
statistical quality.

## Choosing the right starting point

Use the single routing table in [../SKILL.md](../SKILL.md). It is the source of truth for
routing work types; this reference intentionally does not duplicate it. Start from the feared
failure, distinguish specifiable per-input correctness from statistical quality across data,
then add only the supporting layers that cover real additional risks.
