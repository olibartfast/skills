# Selection and Composition

Reference for `select-development-methodologies`. Use this when choosing a development stack
for a unit of work, combining practices across a team or codebase, or explaining why a
particular practice should be added, kept, or dropped.

## Decision sequence

1. **Define the unit.** One feature, slice, bug, refactor, prompt/model change, or component.
   Do not choose for "the whole company" in one pass.
2. **Split by correctness kind.** Mark behavior that is specifiable per input, quality that is
   statistical across representative data (LLM/ML output, classifiers, perception/calibration/
   estimation heuristics), and the boundary between them. They need different verification.
3. **Identify the author and handoff.** Human-written, agent-written, or mixed; single session
   or multi-session; who reviews and who owns the result.
4. **Name the top failure and the evidence.** What would make this wrong? What artifact or
   check would catch it earliest and cheapest? Include blast radius and reversibility.
5. **Pick one primary driver** from the single routing table in
   [../SKILL.md](../SKILL.md), plus only the layers that cover additional real failures.
6. **Map artifacts, owners, gates, and failure response.** If no one will read or run an
   artifact, do not adopt it.
7. **Record the choice and a revisit trigger.** Add a layer when a failure escapes; remove one
   when it produces no decisions or protection.

## Routing

Use the single routing table in [../SKILL.md](../SKILL.md). It covers trivial changes,
behavior-preserving refactors with characterization tests, specifiable bugs and domain rules,
agreement disputes, agent-built SDD work, demonstration-led work, prototypes, statistical
quality governed by EDD, and mixed or regulated products. This reference intentionally does
not duplicate those rows; it expands layering, examples, and the worksheet below.

## Layering patterns

These are patterns, not mandatory templates. Use the smallest stack that covers the actual
risks.

### Specifiable feature, human-written

- Intent: ADD/ATDD if "done" is contested; BDD scenarios for domain behavior; SDD if the work
  is large, ambiguous, or multi-phase.
- Implementation: TDD red-green-refactor; for a behavior-preserving refactor, pass
  characterization tests first, then refactor.
- Verification: automated tests; Demonstration-Driven golden/reference checks when a concrete
  example is the clearest contract.
- PDD: optional acceleration, with human review of the diff.
- EDD: not applicable unless the feature also includes statistical quality (AI/ML output,
  perception, calibration, or estimation heuristics).

Typical stack: **ADD/BDD + TDD (+ DemoDD where useful)**.

### Specifiable feature built by a coding agent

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

### Statistical-quality / AI product feature

- Intent: ADD/ATDD or BDD for product acceptance of specifiable behavior; SDD for agent-written
  application code; a rubric, metric, or quality definition for statistical output.
- Implementation: PDD/agent assistance for code and prompts, with human review.
- Verification:
  - specifiable app code around the model: TDD/BDD;
  - statistical output — model responses or deterministic classifiers/perception/calibration
    heuristics whose quality is judged over data: EDD with traces/error analysis, versioned
    evals, metrics, thresholds, and regression reruns;
  - if the app itself is built by agents: SDD convergence for code against spec.
- Do not assert exact LLM output equality, and do not use an eval pass to waive tests for
  specifiable code.

Typical stack: **ADD/BDD + TDD for app code, SDD if agents write it, EDD for statistical
output**.

### On-device ML inside an app

- App code: TDD/BDD if written by humans; SDD if an agent writes it.
- ML feature: EDD because quality is statistical over representative data, even when fixed
  weights make inference deterministic. Cover precision/recall and output quality plus
  real-device latency, memory, thermal, and battery impact. Simulators and benchmark scores
  alone are not sufficient.
- Acceptance: ADD/ATDD for user-visible criteria and quality thresholds.

Typical stack: **TDD/BDD (or SDD) for specifiable app code + EDD with device metrics for the
ML feature**.

## Reference workflow for an AI-assisted product

A common end-to-end composition, scaled to the work and with Demonstration-Driven checks added
where a concrete reference helps:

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
specs stay living as implementation teaches the team, and a small specifiable change may skip
most rows. Only the statistical-quality portion needs EDD; specifiable code still needs tests,
scenarios, reference checks, and SDD convergence when an agent builds it.

## Worked examples

### 1. Custom CUDA matrix-multiplication kernel

Correctness for a numerical kernel is specifiable per input, so a concrete reference comparison
plus TDD is usually the whole stack.

| Stage | Methodology | Activity | Durable artifact |
| --- | --- | --- | --- |
| 1 | Demonstration-Driven | Compare results against a PyTorch reference with an explicit tolerance and record target-GPU performance. | Executable reference comparison and benchmark fixture. |
| 2 | TDD | Cover shapes, dtypes, invalid inputs, edge cases, numerical tolerance, and regressions while tuning. | Automated correctness and regression tests. |

Why this stack: a reference output and tolerance are meaningful for specifiable per-input
correctness, so do not add SDD, ADD/BDD, or PDD by default. Add ADD/BDD if error behavior or
acceptance criteria are disputed across roles. Add SDD when an agent must implement or evolve
the kernel across sessions under complex constraints and a durable, reviewed contract pays for
itself. Add EDD only if the surrounding feature includes a statistical-quality component, such
as a learned calibration or model-selection layer; PDD may draft candidates but is not a gate.

### 2. Photo organizer with AI tagging

Adapted from the DEV article:

- **SDD** — spec: albums grouped by date, tile preview, AI tags on import, tags editable.
- **ADD/ATDD** — criteria with the PM: one album per month; a tag can be deleted; suggestions
  appear within 60 seconds for a 100-photo import.
- **BDD** — timezone grouping behavior and other domain rules in Given/When/Then, where "done"
  gets ambiguous; specifiable behavior only.
- **TDD** — date logic, tag-edit API, preview pagination; red-green-refactor, whether written
  by a human or an agent.
- **EDD** — AI tagging: collect traces of real imports, read traces, build a failure taxonomy
  (for example, "miscategorizes group photos", "hallucinates tags for non-photo files"), write
  one eval per top failure, fix one variable at a time, rerun.
- **PDD** — accelerate coding and prompt drafting; keep the spec, tests, and evals as the
  durable truth.

This is the clearest example of splitting: specifiable date/tag/UI code follows TDD/BDD/SDD;
statistical tagging quality follows EDD.

### 3. Mobile app with an on-device classifier

- Hand-written screens, navigation, and business logic: TDD/BDD with the platform test tools.
- Agent-written modules: SDD with a spec covering lifecycle, offline sync, and memory rules;
  TDD/BDD checks around the generated code.
- On-device classifier: EDD with a golden set and precision/recall, plus real-device latency,
  peak/steady-state RAM, thermal behavior, and battery impact across device tiers. Fixed
  weights can make inference deterministic, but quality is still judged statistically over
  representative data.
- Acceptance: ADD/ATDD for user-visible criteria and thresholds.
- PDD: implementation speed, not the quality judge.

The split does not change by platform: specifiable app code follows TDD/BDD or SDD depending
on who writes it; the statistical-quality ML feature follows EDD.

## Adoption sequence: start small

Do not roll out all seven practices at once. A workable sequence:

1. **Pick the most consequential failure this week.** Write it down in observable terms.
2. **Adopt one primary practice and one durable artifact.** Example: write a failing test for
   a bug or characterization tests before a refactor; write acceptance criteria for a disputed
   feature; start a one-page spec before an agent builds a multi-session feature; read at
   least ~30 traces by hand and continue toward ~100+ until new failure modes stop appearing
   before building eval infrastructure.
3. **Add one gate.** Define when the artifact must pass and who runs it. Keep the check
   outside the generator's ability to weaken it silently.
4. **Run it on one slice and inspect the evidence.** Did the practice catch the failure or
   change a decision? Did it create paperwork nobody used?
5. **Add a supporting layer only when a real failure escapes.** Add BDD when domain language
   keeps causing misunderstanding; add SDD when agents lose intent across sessions; add EDD
   when AI output quality is unknown.
6. **Remove or simplify practices that do not earn their keep.** Record why.

Common entry points:

- Specifiable code with weak tests → TDD first; for a behavior-preserving refactor, passing
  characterization tests first.
- Agent-built feature with drift/rework → SDD first, then independent TDD/BDD checks.
- Feature with statistical quality and no evidence → EDD first: read traces/representative data
  and do error analysis before buying tooling.
- Cross-role disagreement on "done" → ADD/ATDD first: agree acceptance criteria before code.
- Concrete bug or output that is hard to describe in prose → Demonstration-Driven executable
  repro first.

## Selection worksheet

Copy this into a design note or PR description and keep it short:

```text
Work unit:
Correctness kind (specifiable per input / statistical across data / mixed):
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
- [ ] Per-input specifiable correctness and statistical quality are separated and assigned
      appropriate checks (tests/scenarios/reference comparisons vs. evals with metrics and
      thresholds).
- [ ] Behavior-preserving refactors start from characterization tests rather than a new failing
      test.
- [ ] The top failure mode, blast radius, and reversibility justify the ceremony.
- [ ] Each selected practice has an artifact, owner, and gate; none is just a label.
- [ ] The independent judge rule is explicit: human-approved spec/criteria, protected checks,
      no merging on an agent's say-so.
- [ ] The user gets a smallest first step and a condition for revisiting the choice.
