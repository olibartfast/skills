---
name: audit-agent-platform
description: Audit and harden persistent single-agent and multi-agent platforms across bursty stateful compute, delegated identity and authorization, blast-radius sandboxing, and tamper-proof observability with kill switches. Use when designing autonomous or long-running agent systems, reviewing orchestration, sub-agent spawning, MCP servers, or tool execution code, or hardening production agent infrastructure.
---

# Audit Agent Platform

Evaluate whether a persistent or multi-agent system can run safely at scale.
Adapted from Katelyn Lesse's [The new set of problems for engineers to solve](https://www.katelynlesse.com/blog/new-problems-for-engineers-to-solve) (2026-10-25),
not reproduced: the four problem areas below are operationalized into an audit workflow.

Treat the model as one replaceable component. This skill covers the platform around
it: lifecycle, permissions, isolation, and control.

## Boundary

- **This skill owns:** agent runtime lifecycle, on-behalf-of and inter-agent
  authorization, sandbox blast radius, and stop/observe controls for agent swarms.
- **`design-ai-systems` owns:** end-to-end production AI architecture (data,
  model lifecycle, serving, economics, rollout). Use it when the question is what
  to build and why; use this skill when the question is whether the agent
  platform is safe to run.
- **`orchestrate-ai-coding-workflows` owns:** delegation of coding work to
  planner/worker agents against a repository. Use it to run implementation;
  use this skill to review the permissions and isolation that run sits inside.
- **`harden-cpp-services` / `harden-cpp-software` own:** service resilience and
  code-level quality gates. They complement pillar 3 but do not cover agent
  contagion or kill switches.

## Choose the task

- **New design:** stress a proposal before code exists.
- **Architecture or PR review:** inspect orchestration, tool, MCP, memory, or
  sub-agent code and cite file/line evidence.
- **Production hardening:** close the highest blast-radius gaps first.

## Follow the workflow

### 1. Profile the topology first

Write 2-3 sentences before scoring. Capture:

- single agent vs. orchestrator plus sub-agents vs. peer swarm;
- persistence (minutes, hours, weeks) and what it waits on (tools, models,
  other agents, humans);
- untrusted input exposure (web, issues, docs, code, tool output);
- tool privileges (read-only, repo write, external side effects, credential access).

If topology is unknown, state assumptions explicitly and audit the worst
plausible case.

### 2. Audit infrastructure lifecycle

Agents are isolated, stateful, single-instance workloads that idle for arbitrary
periods and burst unpredictably. Kubernetes-style stateless replicas or stable
numbered stateful sets are the wrong mental model.

Check [platform-audit-rubric.md](references/platform-audit-rubric.md) section 1:

- idle cost and hibernation (snapshot, pause, fast resume);
- state and filesystem survival across restart, migration, and preemption;
- single-instance concurrency (no interchangeable-worker assumptions);
- startup, scale, and quota behavior under burst.

### 3. Audit identity and delegated authorization

Authentication (which workload acted) can borrow microservice patterns such as
workload identity with short-lived certificates. Authorization (what it may do
right now, on whose behalf, for how long) is the open problem.

Check rubric section 2:

- human vs. agent attribution in logs, commits, and downstream calls;
- sub-agent attenuation (narrowed, least-privilege delegation, never ambient
  credential forwarding);
- consent scope and credential TTL for hours-to-weeks runs, including re-approval
  before destructive or external actions;
- inter-agent authentication before accepting delegated work or outputs.

### 4. Audit security and blast-radius isolation

Assume agents execute untrusted code and ingest untrusted content, on top of
core software whose vulnerabilities currently surface faster than patches land.
In multi-agent setups prompt injection is contagious: one compromised agent can
poison peers or shared memory that future agents trust.

Check rubric section 3:

- ephemeral, kernel/VM-isolated sandboxes, never host or orchestrator execution;
- network egress allowlists, hardened kernels/browsers/runtimes where applicable;
- separation of control instructions from untrusted data on message buses,
  vector stores, and shared memory;
- secret isolation via an external proxy boundary, never in env, filesystem,
  or model context.

### 5. Audit observability and halting

You need to see the swarm and stop it atomically. The hard judgment is
distinguishing well-intentioned persistence (creative workarounds, retries)
from compromise.

Check rubric section 4:

- out-of-band, append-only OpenTelemetry traces no agent can modify or delete;
- one kill switch that halts root plus all spawned sub-agents, cancels in-flight
  work, and revokes credentials simultaneously;
- deterministic circuit breakers for retry storms and unmonitored fallback tools;
- explicit owner and runbook for workaround-vs-compromise decisions.

### 6. Produce the deliverable

Default depth: scorecard plus findings. Adapt to request, but always separate
evidence from inference.

1. **System profile:** topology summary from step 1.
2. **Scorecard:** table rating each pillar `Pass` | `At Risk` | `Critical Gap`,
   with one-line justification.
3. **Critical findings and contagion paths:** concrete scenarios
   (for example, sub-agent inherits full PAT and untrusted issue text reaches a
   `gh` call). Cite file/line or mark as design gap. Rate severity as
   **critical** (imminent safety/security/continuity risk), **high** (likely
   hard-requirement failure), **medium** (material operability risk), or
   **low** (bounded improvement). Do not inflate severity because a preferred
   technology is absent.
4. **Prioritized remediations:** ordered by blast-radius reduction first,
   then operability. Each item states smallest effective change and closure
   evidence.

For reviews, do not redesign parts that already satisfy requirements.

## References

- [references/platform-audit-rubric.md](references/platform-audit-rubric.md) — full
  pass/fail rubric, evidence to collect, and failure patterns for all four pillars.
