# Platform Audit Rubric

Operational checklist for `audit-agent-platform`. Adapted from Katelyn Lesse's
[The new set of problems for engineers to solve](https://www.katelynlesse.com/blog/new-problems-for-engineers-to-solve);
see also her follow-up on [secure agent architecture and sandboxing](https://www.katelynlesse.com/blog/secure-agents-architecture-and-sandboxing).
Record evidence and status for each material item; do not turn every question
into a mandatory feature.

## How to use

- Mark each relevant item **addressed**, **assumed**, **open**, or **not applicable**.
- Cite the artifact: file/line, config key, dashboard, or explicit absence.
- For reviews use the finding format at the bottom.

## 1. Infrastructure for bursty, stateful workloads

Source idea: agents are isolated, stateful, single-instance workloads that idle
arbitrarily (waiting on tools, inference, peers, humans) and burst. Runtimes
built for stateless replicas or stable numbered stateful sets mismanage them.

- [ ] Idle behavior is explicit: hibernation, snapshot/pause/fast-resume, or
  scale-to-zero instead of always-on pods or naive stateless retries.
  Evidence: runtime config, idle cost metric, resume latency.
- [ ] Working state (filesystem, checkpoints, conversation/context, in-flight
  tool calls) survives restart, migration, or preemption without corruption
  or duplicate side effects.
- [ ] Single-instance invariant holds: no two replicas can claim the same agent
  identity, lease, or workspace concurrently. Locks, leases, or
  single-flight schedulers are verifiable.
- [ ] Startup, burst scale, and quota/fairness are bounded: cold start target,
  max fan-out, per-tenant ceilings. Normal, peak, and growth loads quantified.
- [ ] New runtime choices (for example, dedicated agent substrate, sandbox
  filesystems) are justified by measured idle/burst profile, not adopted
  speculatively.

Failure patterns: always-on GPU/CPU while awaiting human approval; lost
workspace on container restart; duplicate tool side effects after retry;
stateless retry that replays a destructive action; unbounded sub-agent fan-out
exhausting quota.

## 2. Identity, authentication, and delegated authorization

Source idea: authentication borrows microservice building blocks (workload
identity, short-lived certs over static keys). Authorization for on-behalf-of
and agent-to-agent delegation is wide open, especially over weeks-long runs.

- [ ] Every agent action is attributable: workload identity (for example,
  SPIFFE/SPIRE-style short-lived identity, cloud workload identity) distinct
  from the human principal. Logs, commits, and downstream API calls carry
  `on-behalf-of` claims distinguishing human direct action from agent action.
- [ ] No static, long-lived, or ambient credential forwarding. Delegation mints
  short-lived, scoped tokens at a proxy boundary; scopes strictly narrow at
  each sub-agent hop (attenuation), never widen.
- [ ] Consent is bounded: delegation TTL, re-approval triggers (destructive,
  external, privilege-escalating, or out-of-policy actions), and stale-consent
  expiry for hours-to-weeks runs. Auto-approval for tool calls, if present,
  is scoped to low-risk actions with explicit policy.
- [ ] Inter-agent trust is explicit: peer agents authenticate each other before
  accepting tasks or outputs; cross-agent requests are authorized, not accepted
  on network proximity.
- [ ] Credential revocation is transitive: disabling the root delegation
  invalidates derived sub-agent credentials.

Failure patterns: sub-agent inherits full user PAT/OAuth token; human and agent
actions indistinguishable in audit log; week-old approval reused for a
destructive deploy; compromised peer task accepted without verification;
revoked parent leaves orphaned child credentials active.

## 3. Security and blast-radius isolation

Source idea: vulnerabilities surface faster than patches; thousands of agents
reading untrusted content and writing untrusted code magnify that risk.
Compromise spreads via peer instructions and poisoned shared memory. Answer:
harden the stack and run actions in strongly isolated sandboxes.

- [ ] Agent-generated code, shell commands, and browser sessions never execute
  on the host or orchestrator. Ephemeral microVM/container isolation per task
  with kernel/VM boundary where side effects or untrusted input exist.
- [ ] Egress is deny-by-default with allowlist; ingress from tools and web
  content is treated as untrusted data, never as control instructions.
- [ ] Shared buses, vector stores, and agent memory separate control plane
  from data plane: origin labels, trust levels, and sanitization before
  retrieved content can influence planning. One writer cannot silently upgrade
  its output to system-level instructions for future readers.
- [ ] Underlying stack is hardened and pinned: kernel, browser, runtime, and
  common libraries patched or mitigated, dependencies scanned, images immutable
  and versioned.
- [ ] Secrets never enter agent context: no credentials in environment,
  filesystem, prompts, or traces. Injection happens at an external proxy that
  brokers tool calls.
- [ ] Blast radius is bounded by design: per-agent / per-task isolation units,
  per-tenant ceilings, and explicit statement of what a single compromised
  agent can reach.

Failure patterns: agent `exec` on shared runner; SSRF or exfiltration via
unrestricted egress; PR comment or web page becomes tool directive; poisoned
retrieval reused across sessions as trusted plan; API key visible in trace.

## 4. Observability and system-wide halting

Source idea: OTel tracing across agents that no agent can alter, plus kill
switches that stop the whole system at once and cut credentials. Hardest part
is judgment: persistence can mimic malice (for example, repeated attempts to
reach a non-allowlisted domain).

- [ ] Distributed traces (parent/sub-agent spans, prompts, tool calls, approvals)
  ship out-of-band to append-only storage the agents have no write/delete
  access to. Trace tampering is itself alertable.
- [ ] One atomic kill switch halts root plus all descendants, cancels in-flight
  jobs, and revokes active session credentials simultaneously. Tested, not
  aspirational; owner and runbook assigned.
- [ ] Monitoring drives the switch: alerts on anomalous egress, permission
  escalation attempts, unbounded retries, unmonitored fallback tools, and
  trust-boundary crossings.
- [ ] Deterministic circuit breakers bound retries, fan-out, spend, and tool
  fallback loops. Creative routing around an error (disabling tests, changing
  permissions, trying alternate endpoints) trips a breaker or approval gate.
- [ ] Workaround-vs-compromise triage is defined: who decides, what evidence
  (trace, diff, egress log) is required, and what containment precedes the
  verdict.

Failure patterns: traces stored where agents hold write access; kill stops
parent but orphans children; revoked token leaves derived sessions alive;
retry storm indistinguishable from attack with no breaker; no owner for halt
decision.

## Finding format

```text
[severity] Finding title
Evidence: observed artifact, metric, or explicit absence (file:line or config key)
Impact: blast radius or continuity consequence
Recommendation: smallest effective change
Validation: evidence that will demonstrate closure
Owner/phase: responsible role and delivery stage, when known
```

Severities: **critical** for imminent safety, security, compliance, or
continuity risk; **high** for likely failure of a hard requirement;
**medium** for material operability or evolution risk; **low** for bounded
improvement.
