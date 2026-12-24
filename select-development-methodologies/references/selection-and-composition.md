# Selection and Composition

Reference for `select-development-methodologies`. Use this when choosing a development stack
for a unit of work, combining practices across a team or codebase, or explaining why a
particular practice should be added, kept, or dropped.

## Decision sequence

1. **Define the unit.** One feature, slice, bug, refactor, prompt/model change, or component.
   Do not choose for "the whole company" in one pass.
2. **Split by determinism.** Mark deterministic application code, probabilistic AI/LLM/ML
   output, and the boundary between them. Deterministic code and model output need different
   verification.
3. **Identify the author and handoff.** Human-written, agent-written, or mixed; single session
   or multi-session; who reviews and who owns the result.
4. **Name the top failure and the evidence.** What would make this wrong? What artifact or
   check would catch it earliest and cheapest? Include blast radius and reversibility.
5. **Pick one primary driver** from the routing table below, plus only the layers that cover
   additional real failures.
6. **Map artifacts, owners, gates, and failure response.** If no one will read or run an
   artifact, do not adopt it.
7. **Record the choice and a revisit trigger.** Add a layer when a failure escapes; remove one
   when it produces no decisions or protection.

## Routing table

| Situation | Primary driver | Supporting layers | Why |
| --- | --- | --- | --- |
| Bug in deterministic logic | TDD | Demonstration-Driven repro if it clarifies the failing example | A failing test proves the bug and the fix. |
| Authentication, billing, payments, workflow rules | BDD | TDD for units; ADD/ATDD if acceptance is disputed | Domain rules and shared vocabulary are the main risk. |
| PM, developer, tester, and business owner disagree on "done" | ADD/ATDD | BDD scenarios; TDD | Acceptance criteria create a pre-code contract and sign-off. |
| Greenfield feature or app built by coding agents across sessions | SDD | ADD/BDD; TDD; Demonstration-Driven examples where concrete; EDD if AI output ships | A durable spec anchors intent; convergence checks the result. |
| Numerical kernel, parser, renderer, formatter, or regression repro with a clear reference | Demonstration-Driven Development | TDD for edge cases and regression; BDD/ADD for invalid inputs and acceptance; SDD for constraints; PDD for implementation | A concrete reference output or implementation makes the target tangible. |
| Cheap reversible prototype or unclear problem | PDD | Demonstration-Driven example or acceptance criteria as an exit condition | Speed matters; do not confuse the prototype with production evidence. |
| Chatbot, RAG pipeline, agent, summarizer, classifier, or on-device ML feature | EDD | TDD/BDD for deterministic app code; SDD if an agent writes that code; ADD for product acceptance | Output is probabilistic; exact-match tests do not apply. |
| Prompt, model, or retrieval change | EDD | TDD/BDD for surrounding deterministic logic | You cannot know whether quality improved without rerunning evals. |
| Mobile app with an on-device ML feature | Split | App code: TDD/BDD if human-written or SDD if agent-written. ML feature: EDD plus device metrics | Output quality and hardware constraints are separate failure surfaces. |
| Large regulated or hard-to-reverse feature | SDD + ADD/ATDD | BDD, TDD, Demonstration-Driven reference cases, EDD for AI parts | Multiple failure surfaces justify strong traceability and independent checks. |
| Typo, comment, or trivial mechanical change | No heavyweight methodology | Existing CI and quick review | Ceremony should be proportional; do not create a spec packet for a typo. |

## Layering patterns

These are patterns, not mandatory templates. Use the smallest stack that covers the actual
risks.

### Deterministic feature, human-written

- Intent: ADD/ATDD if "done" is contested; BDD scenarios for domain behavior; SDD if the work
  is large, ambiguous, or multi-phase.
- Implementation: TDD red-green-refactor.
- Verification: automated tests; Demonstration-Driven golden/reference checks when a concrete
  example is the clearest contract.
- PDD: optional acceleration, with human review of the diff.
- EDD: not applicable unless the feature includes probabilistic AI output.

Typical stack: **ADD/BDD + TDD (+ DemoDD where useful)**.

### Deterministic feature built by a coding agent

- Intent: SDD with a human-approved spec and convergence check; ADD/ATDD for acceptance;
  BDD scenarios for domain behavior; Demonstration-Driven reference examples if showing is
  clearer.
- Implementation: PDD or agent execution against the spec; TDD/BDD checks authored or reviewed
  independently of the code generator.
- Verification: run the suite yourself; verify spec convergence; review the full diff;
  ensure the generator cannot silently weaken the checks.
- PDD alone is not enough: prompts are ephemeral and the agent can write tests that pass
  rather than tests that verify.

Typical stack: **SDD + ADD/BDD + TDD (+ DemoDD)**, with **PDD** as an interface for drafting
and iteration, not as the source of truth.

### AI/LLM product feature

- Intent: ADD/ATDD or BDD for product acceptance of deterministic behavior; SDD for
  agent-written application code; a rubric or quality definition for AI output.
- Implementation: PDD/agent assistance for code and prompts, with human review.
- Verification:
  - deterministic app code around the model: TDD/BDD;
  - probabilistic model output: EDD — traces, error analysis, versioned evals, thresholds,
    regression reruns;
  - if the app itself is built by agents: SDD convergence for code against spec.
- Do not assert exact LLM output equality, and do not use an eval pass to waive deterministic
  tests.

Typical stack: **ADD/BDD + TDD for app code, SDD if agents write it, EDD for model output**.

### On-device ML inside an app

- App code: TDD/BDD if written by humans; SDD if an agent writes it.
- ML feature: EDD always, covering precision/recall and output quality plus real-device
  latency, memory, thermal, and battery impact. Simulators and benchmark scores alone are not
  sufficient.
- Acceptance: ADD/ATDD for user-visible criteria and quality thresholds.

Typical stack: **TDD/BDD (or SDD) for app code + EDD with device metrics for the ML feature**.

## Reference workflow for an AI-assisted product

A common end-to-end composition from the supplied notes, scaled to the work and with
Demonstration-Driven checks added where a concrete reference helps:

| Phase | Practice | Output |
| --- | --- | --- |
| Requirements | ADD/ATDD | Acceptance criteria agreed before code |
| Architecture and design | SDD | Technical specification, constraints, and plan |
| Development | PDD / AI-assisted implementation | Reviewed implementation candidates |
| Concrete reference/example | Demonstration-Driven Development | Executable example, golden output, or reference comparison |
| Unit verification | TDD | Unit and regression tests |
| Integration/behavior verification | BDD | Behavioral scenario checks in shared language |
| AI quality assurance | EDD | Traces, failure taxonomy, eval datasets, thresholds |
| Final verification | SDD convergence | Evidence that implementation matches the specification |

This is a pattern, not a rigid waterfall: EDD error analysis loops as new traces arrive, SDD
specs stay living as implementation teaches the team, and a small deterministic change may
skip most rows. Only the AI-output portion needs EDD; the deterministic code still needs
TDD/BDD/SDD-appropriate verification.

## Worked examples

### 1. Custom CUDA matrix-multiplication kernel

This is the example from the supplied comparison: SDD defines the contract, Demonstration-Driven
Development anchors the expected output against PyTorch, BDD covers input shapes and invalid
inputs, TDD writes correctness/edge/regression tests, and PDD uses an LLM for implementation
and optimization.

| Stage | Methodology | Activity | Durable artifact |
| --- | --- | --- | --- |
| 1 | SDD | Define tensor dimensions, dtypes, precision, supported GPU architectures, interface, and performance constraints. | Kernel specification with contract and performance target. |
| 2 | ADD/ATDD | Agree on acceptance: tolerance against reference, supported shapes, error behavior, benchmark threshold, target hardware. | Acceptance criteria and benchmark threshold before implementation. |
| 3 | BDD | Define behavior for valid shapes, unsupported shapes, invalid inputs, and device/dtype errors. | Behavioral scenarios or acceptance cases. |
| 4 | Demonstration-Driven | Compare deterministic results against a PyTorch reference implementation, including tolerance and performance measurement. | Executable reference comparison and benchmark fixture. |
| 5 | TDD | Write correctness, edge-case, numerical-tolerance, and regression tests; red-green-refactor the host/device code. | Automated test suite. |
| 6 | PDD | Use an LLM to generate and optimize CUDA candidates from the spec, tests, and reference; review each diff and iterate. | Prompt/iteration logs and reviewed candidate code. |
| 7 | Verification | Run tests, reference comparison, benchmark on target GPU, and spec-convergence check. EDD is not needed: the kernel is deterministic, so EDD's probabilistic evals do not apply. | Passing tests, benchmark evidence, convergence record. |

Why this stack: the output is deterministic, so a single reference result and tolerance are
meaningful. PDD speeds up implementation and tuning, but it cannot replace the specification,
reference comparison, tests, or benchmark gate. If the kernel's surrounding feature later
includes an AI model that selects algorithms or generates code at runtime, that separate
probabilistic component needs EDD.

### 2. Photo organizer with AI tagging

Adapted from the DEV article:

- **SDD** — spec: albums grouped by date, tile preview, AI tags on import, tags editable.
- **ADD/ATDD** — criteria with the PM: one album per month; a tag can be deleted; suggestions
  appear within 60 seconds for a 100-photo import.
- **BDD** — timezone grouping behavior and other domain rules in Given/When/Then, where "done"
  gets ambiguous; deterministic behavior only.
- **TDD** — date logic, tag-edit API, preview pagination; red-green-refactor, whether written
  by a human or an agent.
- **EDD** — AI tagging: collect traces of real imports, read traces, build a failure taxonomy
  (for example, "miscategorizes group photos", "hallucinates tags for non-photo files"), write
  one eval per top failure, fix one variable at a time, rerun.
- **PDD** — accelerate coding and prompt drafting; keep the spec, tests, and evals as the
  durable truth.

This is the clearest example of splitting: deterministic date/tag/UI code follows
TDD/BDD/SDD; the probabilistic tagging feature follows EDD.

### 3. Mobile app with an on-device classifier

- Hand-written screens, navigation, and business logic: TDD/BDD with the platform test tools.
- Agent-written modules: SDD with a spec covering lifecycle, offline sync, and memory rules;
  TDD/BDD checks around the generated code.
- On-device classifier: EDD with a golden set and precision/recall, plus real-device latency,
  peak/steady-state RAM, thermal behavior, and battery impact across device tiers.
- Acceptance: ADD/ATDD for user-visible criteria and thresholds.
- PDD: implementation speed, not the quality judge.

The split does not change by platform: deterministic app code follows TDD/BDD or SDD
depending on who writes it; the AI/ML feature follows EDD.

## Adoption sequence: start small

Do not roll out all seven practices at once. A workable sequence:

1. **Pick the most consequential failure this week.** Write it down in observable terms.
2. **Adopt one primary practice and one durable artifact.** Example: write a failing test for
   a bug; write acceptance criteria for a disputed feature; start a one-page spec before an
   agent builds a multi-session feature; read 30 traces before creating eval infrastructure.
3. **Add one gate.** Define when the artifact must pass and who runs it. Keep the check
   outside the generator's ability to weaken it silently.
4. **Run it on one slice and inspect the evidence.** Did the practice catch the failure or
   change a decision? Did it create paperwork nobody used?
5. **Add a supporting layer only when a real failure escapes.** Add BDD when domain language
   keeps causing misunderstanding; add SDD when agents lose intent across sessions; add EDD
   when AI output quality is unknown.
6. **Remove or simplify practices that do not earn their keep.** Record why.

Common entry points:

- Deterministic code with weak tests → TDD first.
- Agent-built feature with drift/rework → SDD first, then independent TDD/BDD checks.
- AI feature with no quality evidence → EDD first: read traces and do error analysis before
  buying tooling.
- Cross-role disagreement on "done" → ADD/ATDD first: agree acceptance criteria before code.
- Concrete bug or output that is hard to describe in prose → Demonstration-Driven executable
  repro first.

## Selection worksheet

Copy this into a design note or PR description and keep it short:

```text
Work unit:
Deterministic / probabilistic / mixed:
Author(s) and reviewers:
Top failure(s) to prevent:
Blast radius and reversibility:
Existing artifacts and checks:
Primary practice:
Supporting layers (and why each is needed):
Durable artifacts and locations:
Owners / approvers:
Gates and commands (when each runs):
Independence rule (who can change the judge?):
Explicitly not adopting (and why):
Revisit trigger / date:
```

## Recommendation checklist

Before returning a recommendation, check:

- [ ] The recommendation names a primary practice and does not treat every practice as mandatory.
- [ ] Deterministic code and probabilistic AI output are split and assigned appropriate checks.
- [ ] The top failure mode, blast radius, and reversibility justify the ceremony.
- [ ] Each selected practice has an artifact, owner, and gate; none is just a label.
- [ ] The independent judge rule is explicit: human-approved spec/criteria, protected checks,
      no merging on an agent's say-so.
- [ ] The user gets a smallest first step and a condition for revisiting the choice.
