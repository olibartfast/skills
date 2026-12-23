# Verification Practices: TDD, BDD, ADD, SDD, and EDD

Reference for `adapt-ai-assisted-teamwork`. Synthesizes the practitioner guide
[TDD, BDD, ADD, SDD, EDD: Which Do You Actually Need? A Practical Guide for the AI Era](https://dev.to/iamyuvaraj/tdd-bdd-add-sdd-edd-which-do-you-actually-need-a-practical-guide-for-the-ai-era-3n45)
by Yuvaraj (DEV Community, October 29, 2026) with the course's workflow processes. The article
is a practitioner synthesis, not peer-reviewed research; tool names and claims change, so use
it as a decision guide and validate practices locally.

**Acronym caution:** the article uses **ADD** for **Acceptance-Driven Development** (usually
written **ATDD**, Acceptance Test-Driven Development). "ADD" is also used elsewhere for
AI-Driven Development; spell out the term or use ATDD to avoid confusion. These practices are
**verification layers**, not new cells in the course's six-factor matrix.

## Different practices answer different questions

All five ask, "How do we know the software does what we wanted?" at different levels.

| Practice | Full name | What it verifies | Use when | Relation to course |
| --- | --- | --- | --- | --- |
| **TDD** | Test-Driven Development | Deterministic code — red, green, refactor | Fixing logic bugs, building deterministic units/APIs, proving a change works | Course workflow process "Test-driven development" |
| **BDD** | Behavior-Driven Development | Observable behavior in shared domain language | Business rules, auth/billing/payment behavior, cross-role understanding; Given/When/Then scenarios | Course workflow process "Behavior-driven development" |
| **ADD / ATDD** | Acceptance-Driven / Acceptance Test-Driven Development | The team's agreement on what "done" means | PM, developer, tester, and business owner must sign off on acceptance criteria before code starts | Complements the course's acceptance criteria, spec, and behavior processes |
| **SDD** | Spec-Driven Development | Whether an AI agent's work matches a durable specification | New feature or app built with coding agents, especially across sessions or model swaps | Course workflow process "Spec-driven development"; pair with `apply-spec-driven-development` for artifacts |
| **EDD** | Eval-Driven Development | Quality of probabilistic AI/LLM output shipped as part of the product | Chatbots, RAG systems, agents, classifiers, summarizers, model/prompt/retrieval changes | Adds a verification layer when the feature itself is AI; pair with `design-ai-systems` for production AI architecture |

## Choose by the failure you are trying to prevent

Start with the practice closest to the risk, then layer others as needed.

| Situation | Start with | Why |
| --- | --- | --- |
| Bug fix in deterministic logic | **TDD** | A failing test reproduces the bug and proves the fix |
| Authentication, billing, payment, or workflow rules | **BDD** (+ TDD) | Given/When/Then scenarios keep domain rules and shared vocabulary explicit |
| Stakeholders disagree on "done" | **ADD / ATDD** | Acceptance criteria are written and agreed before implementation |
| Greenfield feature or app built with coding agents | **SDD** | A durable spec anchors the agent across prompts, sessions, and handoffs |
| Chatbot, RAG pipeline, LLM feature, or agent | **EDD** (+ tests for deterministic code) | Asserting one exact string fails on valid variation; evaluate distributions of outputs |
| Swapping model, prompt, or retrieval setup | **EDD** | Same input, different model/quality; rerun evals and regressions |
| A real product spanning deterministic code and AI output | **Layer them** | Each layer verifies a different source of failure |

A typical stack looks like this, from intent down to output quality:

```text
SDD       spec, constraints, and design decisions — what we decided to build
ADD/BDD   accepted criteria and behavioral scenarios — what "done" means
TDD       deterministic unit and integration tests — does the code work
EDD       evals for the AI/LLM parts — is the probabilistic output good enough
```

Deterministic application code still follows TDD/BDD or SDD based on who writes it. Only the
AI/LLM output inside the product needs EDD.

## SDD and EDD are complements, not competitors

| | SDD | EDD |
| --- | --- | --- |
| Primary user | App developers using coding agents | Teams building AI/LLM-powered product features |
| What is verified | Does the generated code satisfy the specification? | Does the AI output meet quality criteria? |
| Failing signal | A deterministic test or scenario fails | An eval score or pass rate falls below threshold |
| Evidence | Spec, tests, scenarios, implementation convergence | Traces, error taxonomy, eval sets, rubrics, regression thresholds |
| Done means | The component meets the spec contract | Output quality is consistently acceptable on representative cases |

In one sentence: **SDD verifies that the agent built what you specified; EDD verifies that
what you built is actually good.** Do not use SDD's deterministic checks to claim probabilistic
quality, and do not use EDD to excuse missing unit tests in deterministic code.

## EDD workflow: error analysis first

The article emphasizes learning failure modes from real behavior before building a large
eval suite. EDD work is iterative:

1. **Run the system and collect traces.** Record representative sessions: inputs, messages,
   tool calls, retrieval context, and outputs.
2. **Do error analysis.** Read real traces, note failures, and group them into a failure
   taxonomy. Look for patterns; do not start from a list of imagined failures.
3. **Build evals for the failure modes that matter.** Start with cheap deterministic checks
   where possible — schema/JSON assertions, required tool calls, forbidden content — and use
   LLM-as-judge for judgment calls after validating it against human labels. Prefer binary
   pass/fail per failure mode over vague 1–5 ratings.
4. **Fix one variable at a time, rerun, and compare.** Change a prompt, model, or retrieval
   setting individually; rerun evals and regression checks; repeat with new traces.

A golden dataset is valuable, but it should **grow out of error analysis** as versioned
representative examples and expected quality. Write evals for failures you found, not failures
you guessed. One exception: a known hard constraint such as "must never mention a competitor"
can be encoded before launch because it is a known boundary rather than a prediction.

Additional guardrails:

- Do not chase a 100% eval pass rate; it often indicates soft or leaked evals. Track meaningful
  hard checks and ratchet thresholds deliberately.
- Do not buy an eval platform before reading traces. The data and error analysis are the
  practice; tooling is support.
- For on-device ML, include real-device latency, memory, and thermal/battery impact alongside
  output quality; simulators and benchmark scores are not enough.
- EDD is not the right tool for deterministic code with no AI in the loop.
- For production AI architecture, data, serving, and governance, use `design-ai-systems`; this
  skill only decides where EDD fits in the team's verification workflow.

## Common verification failures

- **Trusting the agent's green light.** "Tests passed" means the existing tests passed, not
  that the change is correct. Run the suite yourself, inspect the diff and evidence, and check
  what the tests do not cover.
- **TDD theater.** Tests written after the code that merely mirror the implementation instead
  of stating intent. Write the failing test first when practical, or at minimum define the
  expected behavior before implementation.
- **Spec rot.** The spec and shipped behavior drift apart unnoticed. Keep the spec living and
  re-verify convergence; a spec that is never rechecked becomes folklore.
- **Evals for imagined failures.** A large eval suite written before observing the system
  measures expectations, not product quality. Error analysis comes first.
- **Platform before practice.** A dashboard cannot substitute for reading traces and
  classifying failures.
- **Mixing determinism and probability.** Exact-match asserts on valid LLM variation produce
  flaky failures; soft evals on deterministic logic hide real bugs.

## How this fits the course framework

The six-factor framework still chooses one primary workflow process for a feature. Verification
practices layer onto that choice:

- If the process is **spec-driven**, clarify acceptance criteria with ADD/ATDD and derive
  BDD/TDD checks as appropriate.
- If the process is **test-driven**, define what "correct" means before generating tests, and
  keep tests from merely mirroring implementation.
- If the process is **behavior-driven**, use Given/When/Then scenarios as the shared behavioral
  contract.
- If the process is **prompt-driven** for a quick prototype, add stronger verification before
  promoting it to production or giving it higher blast radius.
- If the feature includes **AI/LLM output**, add EDD regardless of the coding workflow; define
  the eval loop and ownership in the team harness.

Durable specifications, acceptance criteria, tests, and eval results belong in the shared team
harness so they survive beyond an agent chat.
