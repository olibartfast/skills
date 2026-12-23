# Teamwork Evaluation Framework

Reference for `adapt-ai-assisted-teamwork`. The six-input framework and matrix rules
reproduce the DeepLearning.AI course's evaluation tool so recommendations can be computed
consistently and discussed. The rules are a conversation starter, not a validated
prediction; teams should override them when local constraints or evidence justify it.

## Inputs and anchors

Rate every factor for the specific project or feature from 1 to 5. Higher is not "better":
each scale runs from one extreme to the other.

| Input | 1 | 5 | Higher means | Feeds |
| --- | --- | --- | --- | --- |
| **Blast Radius** | Low stakes, such as an internal prototype | Regulated, legally sensitive, or high risk of technical damage | More risk and scrutiny | Composition, AI delegation |
| **Team Breadth** | Specialists in narrow lanes | Generalists spanning many roles | More generalist coverage | Composition |
| **Coupling** | Work splits into parallel slices | Work is one tightly coupled block | Harder to parallelize | Collaboration |
| **Urgency** | Non-urgent; correctness and quality first | Urgent; speed to ship matters | More time pressure | Collaboration |
| **Spec Ambiguity** | Crisp; "done" is clearly known | Unclear; still discovering what to build | More uncertainty | Process |
| **Reversibility** | Irreversible or costly to unwind | Easily reversed | Easier to undo mistakes | Process, AI delegation |

Common scoring mistakes:

- **Inverting Reversibility.** Low reversibility (1–2) is irreversible; high reversibility
  (4–5) is easy to undo. This follows the interactive framework's anchors and tables. The
  course glossary text reverses this wording; see
  [glossary.md](glossary.md#7-evaluation-framework) for the conflict note.
- **Confusing urgency with importance.** A regulated tax form can be important but
  non-urgent; a conference demo can be urgent but low stakes.
- **Scoring the organization instead of the feature.** One team can use different setups for
  a prototype, a customer-facing feature, and a compliance filing.

## Matrix rules

The tables below show the recommendations the bundled script returns. Rows are the vertical
axis; columns are the horizontal axis. Both axes run 1–5.

### Team composition: Blast Radius × Team Breadth

Rows are **Team Breadth** (5 = generalists); columns are **Blast Radius** (5 = regulated).

| Team Breadth ↓ / Blast Radius → | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 5 | Builder | Builder | Builder | PM–Engineer | Squad |
| 4 | Builder | Builder | Builder | PM–Engineer | Squad |
| 3 | PM–Engineer | PM–Engineer | PM–Engineer | PM–Engineer | Squad |
| 2 | Squad | Squad | Squad | Squad | Squad |
| 1 | Squad | Squad | Squad | Squad | Squad |

Rule: Builder-oriented when team breadth is generalist (≥4) and blast radius is low to
moderate (≤3); Cross-functional squad when blast radius is very high (5) or team breadth is
specialist-heavy (≤2); otherwise PM–Engineer partnership (including blast radius 4 with
breadth ≥3, or breadth 3 with blast radius ≤4).

### Collaboration workflow: Coupling × Urgency

Rows are **Urgency** (5 = urgent); columns are **Coupling** (5 = tightly coupled).

| Urgency ↓ / Coupling → | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 5 | Parallel | Parallel | Iterative | Iterative | Iterative |
| 4 | Parallel | Parallel | Iterative | Iterative | Iterative |
| 3 | Parallel | Parallel | Iterative | Iterative | Iterative |
| 2 | Sequential | Sequential | Sequential | Iterative | Iterative |
| 1 | Sequential | Sequential | Sequential | Iterative | Iterative |

Rule: Parallel team collaboration when work is parallelizable (coupling ≤2) and urgent
(urgency ≥3); Iterative coauthoring when work is tightly coupled (coupling ≥4) or moderately
coupled and urgent (coupling 3, urgency ≥3); otherwise Sequential handoffs.

### AI delegation level: Blast Radius × Reversibility

Rows are **Reversibility** (5 = easy to undo); columns are **Blast Radius** (5 = regulated).

| Reversibility ↓ / Blast Radius → | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 5 | AI decides | AI decides | AI proposes, human ratifies | Human decides | Human decides |
| 4 | AI decides | AI decides | AI proposes, human ratifies | Human decides | Human decides |
| 3 | AI proposes, human ratifies | AI proposes, human ratifies | AI proposes, human ratifies | Human decides | Human decides |
| 2 | Human decides | Human decides | Human decides | Human decides | Human decides |
| 1 | Human decides | Human decides | Human decides | Human decides | Human decides |

Rule: Human decides when reversibility is low (≤2) or blast radius is high (≥4); AI decides
when blast radius is low (≤2) and reversibility is high (≥4); otherwise AI proposes and a
human ratifies. This is authority over project decisions, not permission for agents to write
code; humans remain accountable for consequences.

### Workflow process: Spec Ambiguity × Reversibility

Rows are **Reversibility** (5 = easy to undo); columns are **Spec Ambiguity** (5 = unclear).

| Reversibility ↓ / Spec Ambiguity → | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| 5 | Demonstration | Demonstration | Behavior | Prompt | Prompt |
| 4 | Demonstration | Demonstration | Behavior | Prompt | Prompt |
| 3 | Test | Test | Behavior | Spec | Spec |
| 2 | Test | Test | Behavior | Spec | Spec |
| 1 | Test | Test | Behavior | Spec | Spec |

Rule: Spec-driven when ambiguity is unclear (≥4) and reversibility is moderate or low (≤3);
Prompt-driven when ambiguity is unclear (≥4) and work is easily reversible (≥4);
Demonstration-driven when spec is crisp (≤2) and work is easily reversible (≥4); Test-driven
when spec is crisp (≤2) and reversibility is moderate or low (≤3); Behavior-driven when
ambiguity is in the middle (3), regardless of reversibility.

Processes can be combined; for example, mockups from demonstration-driven work can be an
input to a spec. Early discovery can use lighter processes while the product is still being
shaped, then move to more rigorous ones as uncertainty falls or stakes rise.

## Worked case study

The course follows ACME FinTech and three features with different needs. The scores below
are one consistent set that reproduces the course's stated recommendations; exact slider
values shown in the video can vary by a point and still land in the same cells.

| Feature | Blast Radius | Team Breadth | Coupling | Urgency | Spec Ambiguity | Reversibility | Recommended setup |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Smart Categories** — suggest transaction categories; customer accepts, adjusts, or dismisses before the ledger is posted; conference deadline next month | 3 | 3 | 3 | 4 | 4 | 3 | PM–Engineer partnership; iterative coauthoring; spec-driven; AI proposes, human ratifies |
| **Insights Sandbox** — internal throwaway playground with de-identified data to test dozens of ideas | 1 | 5 | 1 | 3 | 5 | 5 | Builder-oriented team; parallel team collaboration; prompt-driven/vibe coding; AI decides |
| **1099-NEC filing** — regulated annual tax form; accuracy critical and must be right the first time | 5 | 1 | 1 | 1 | 1 | 1 | Cross-functional squad; sequential handoffs; test-driven; human decides |

The comparison is intentionally varied: the same company uses three different setups because
the features differ in risk, coupling, urgency, clarity, and reversibility. The framework's
recommendations are a guide; discuss and justify deviations with the team.

## Incremental rollout

The course's closing advice is to avoid reorganizing everything at once because that is hard
to unwind and disrupts team dynamics. Instead:

1. Pick one or a few changes for the next sprint.
2. Keep the baseline for signals already tracked, such as time to first review, rework rate,
   features released, and cycle time.
3. Compare before and after, watching for side effects.
4. Keep, adjust, or revert the change, then iterate.

In the ACME FinTech example, the team applied Review-column WIP limits, clarified decision
owners per stage, delegated some review to AI where appropriate, built shared memory through
documentation, and requested smaller code changes. PRs kept growing, but more importantly
features released increased while time to first review and rework rate dropped.
