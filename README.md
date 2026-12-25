# Agent Skills

Portable agent skills derived from practical engineering repositories and technical guides. Each
package contains a `SKILL.md` and can be installed independently in compatible coding agents.

## Install with `npx`

Install every skill in this repository for every agent supported by the
[`skills`](https://github.com/vercel-labs/skills) CLI:

```bash
npx skills@latest add olibartfast/skills --all
```

List the available skills without installing them:

```bash
npx skills@latest add olibartfast/skills --list
```

Install one skill for all supported agents:

```bash
npx skills@latest add olibartfast/skills \
  --skill profile-optimize-cuda \
  --agent '*' \
  --yes
```

Install all skills for a specific agent:

```bash
npx skills@latest add olibartfast/skills \
  --skill '*' \
  --agent codex \
  --yes
```

Project installation is the default. Add `--global` to make the selected skills available to the
selected agents across all projects.

### Install by topic

Use the bundled scripts to install one complete topic for agents detected by the `skills` CLI:

```bash
./scripts/install-meta-horizon-skills.sh
./scripts/install-cpu-optimization-skills.sh
./scripts/install-cpp-architecture-skills.sh
./scripts/install-cuda-parallel-programming-skills.sh
./scripts/install-ai-coding-workflow-skills.sh
```

The scripts install non-interactively into the current project without hardcoding an agent.
Pass additional supported `skills add` options after the script name; for example:

```bash
./scripts/install-cuda-parallel-programming-skills.sh --global
./scripts/install-cuda-parallel-programming-skills.sh --agent codex
./scripts/install-cuda-parallel-programming-skills.sh --agent '*'
```

## Skill Catalog

### Meta Horizon OS and Meta Quest

| Skill | Purpose |
| --- | --- |
| [`research-meta-horizon-docs`](research-meta-horizon-docs/) | Find current official documentation and API guidance across Horizon build paths |
| [`build-meta-quest-unity`](build-meta-quest-unity/) | Build, debug, and optimize Meta Quest applications in Unity |
| [`build-meta-quest-unreal`](build-meta-quest-unreal/) | Build, debug, and optimize Meta Quest applications in Unreal Engine |
| [`build-meta-spatial-sdk-apps`](build-meta-spatial-sdk-apps/) | Build spatial and hybrid Android applications with Meta Spatial SDK |
| [`adapt-android-apps-horizon`](adapt-android-apps-horizon/) | Adapt conventional Android applications for Meta Horizon OS |
| [`build-meta-quest-native`](build-meta-quest-native/) | Build native C/C++ Meta Quest applications with OpenXR |
| [`build-meta-quest-webxr`](build-meta-quest-webxr/) | Build immersive web experiences for Meta Quest Browser |

### CPU Optimization

| Skill | Purpose |
| --- | --- |
| [`diagnose-cpu-performance`](diagnose-cpu-performance/) | Classify CPU bottlenecks from source, benchmarks, compiler output, and hardware counters |
| [`review-cpp-simd`](review-cpp-simd/) | Review C++ kernels for auto-vectorization and portable SIMD readiness |
| [`optimize-gemm-performance`](optimize-gemm-performance/) | Implement and tune cache-aware, SIMD, packed GEMM kernels from a measured baseline |
| [`author-cpu-optimization-lab`](author-cpu-optimization-lab/) | Create deterministic, benchmark-driven C++17 optimization labs |

### AI Coding Workflows

| Skill | Purpose |
| --- | --- |
| [`orchestrate-ai-coding-workflows`](orchestrate-ai-coding-workflows/) | Delegate approved coding phases across models with explicit permissions, handoffs, and measurement |
| [`adapt-ai-assisted-teamwork`](adapt-ai-assisted-teamwork/) | Diagnose AI-era bottlenecks and redesign team composition, workflows, decision ownership, AI delegation, and review harnesses |
| [`audit-agent-platform`](audit-agent-platform/) | Audit persistent and multi-agent platforms across bursty compute, delegated auth, sandbox blast radius, and kill switches |
| [`choose-agent-workflow`](choose-agent-workflow/) | Recommend a coordination setup and its trade-offs without executing the workflow |
| [`apply-spec-driven-development`](apply-spec-driven-development/) | Develop features from living project and feature specs with thin phases and validation defined before implementation |
| [`select-development-methodologies`](select-development-methodologies/) | Select and layer demonstration-, behavior-, prompt-, test-, spec-, acceptance-, and eval-driven practices by risk and artifact type |
| [`design-ai-systems`](design-ai-systems/) | Design, review, and evolve production AI systems around measurable business outcomes |

For an explanation of multi-tier pyramids and their alternatives, read the
[agent coordination workflow guide](choose-agent-workflow/README.md).

### Model Selection

| Skill | Purpose |
| --- | --- |
| [`select-opencode-free-models`](select-opencode-free-models/) | Verify free-model privacy, region, availability, limits, and deprecations before assigning agent roles |
| [`select-local-llm-models`](select-local-llm-models/) | Size and verify local GGUF, EXL3, FP8, and NVFP4 models against GPU VRAM or Mac unified memory using agentic benchmarks |

### Cloud Compute

| Skill | Purpose |
| --- | --- |
| [`cleanup-brev-job-instances`](cleanup-brev-job-instances/) | Preserve completed job results, then delete and verify removal of the NVIDIA Brev instance |

### Git Workflows

| Skill | Purpose |
| --- | --- |
| [`manage-gitflow-workflow`](manage-gitflow-workflow/) | Manage Gitflow features, releases, and hotfixes with safe integration, tagging, and back-merges |
| [`manage-trunk-based-development`](manage-trunk-based-development/) | Integrate small changes into a releasable trunk with short-lived branches, feature flags, and trunk-first release fixes |
| [`generate-changelog`](generate-changelog/) | Draft Keep a Changelog release notes from git history with semver guidance |
| [`cleanup-merged-git-branches`](cleanup-merged-git-branches/) | Verify branches are merged into develop, then delete them locally and remotely |

### C++ Architecture and Design

| Skill | Purpose |
| --- | --- |
| [`modernize-cpp-design`](modernize-cpp-design/) | Select modern C++ design mechanisms and simplify legacy pattern implementations |
| [`modernize-cpp-boundaries`](modernize-cpp-boundaries/) | Isolate legacy code and external APIs behind safe modern C++ boundaries |
| [`modernize-cpp-project-layout`](modernize-cpp-project-layout/) | Organize C++ headers, sources, apps, tests, and CMake into a clear, behavior-preserving modern layout |
| [`compose-cpp-components`](compose-cpp-components/) | Build explicit dependency graphs, composition roots, factories, and plugin registries |
| [`engineer-cpp-dataflows`](engineer-cpp-dataflows/) | Design bounded, low-latency C++ pipelines with explicit ownership and backpressure |
| [`model-cpp-domain-services`](model-cpp-domain-services/) | Separate domain logic from persistence, transport, and deployment concerns |
| [`harden-cpp-services`](harden-cpp-services/) | Add deadlines, bounded retries, circuit breakers, bulkheads, and graceful degradation |
| [`engineer-modern-cmake`](engineer-modern-cmake/) | Design maintainable target-based CMake builds and configuration matrices |
| [`manage-cpp-dependencies`](manage-cpp-dependencies/) | Resolve C++ dependencies reproducibly across package providers and offline environments |
| [`test-cpp-software`](test-cpp-software/) | Design risk-based unit, integration, property, concurrency, and benchmark tests |
| [`harden-cpp-software`](harden-cpp-software/) | Apply proportional warnings, analysis, sanitizer, fuzzing, and CI quality gates |

### CUDA Parallel Programming

| Skill | Purpose |
| --- | --- |
| [`select-cuda-parallel-patterns`](select-cuda-parallel-patterns/) | Select and compose CUDA patterns for a GPU workload |
| [`implement-cuda-data-primitives`](implement-cuda-data-primitives/) | Implement reductions, scans, maps, gathers, scatters, and histograms |
| [`optimize-cuda-memory-locality`](optimize-cuda-memory-locality/) | Design tiled and stencil kernels around reuse and memory locality |
| [`coordinate-cuda-thread-groups`](coordinate-cuda-thread-groups/) | Use warp primitives and Cooperative Groups safely |
| [`pipeline-cuda-streams`](pipeline-cuda-streams/) | Overlap transfers and computation with asynchronous stream pipelines |
| [`profile-optimize-cuda`](profile-optimize-cuda/) | Diagnose CUDA bottlenecks with NVIDIA profiling tools |

## Manual installation

If `npx` is unavailable, copy one complete skill directory into the skills directory recognized
by your agent:

```bash
cp -r diagnose-cpu-performance ~/.codex/skills/
cp -r select-cuda-parallel-patterns ~/.codex/skills/
```

Keep the complete package together, including `SKILL.md`, `agents/`, and any `references/`,
`scripts/`, or `assets/` directories.

## Sources

The CPU optimization collection is based on
[`olibartfast/cpu-optimizations-lab`](https://github.com/olibartfast/cpu-optimizations-lab),
including its branch-prediction benchmark, performance rules, lab-authoring conventions, and
static MCP learning assistant.

The GEMM optimization skill is based on
[LAFF-On Programming for High Performance](https://www.cs.utexas.edu/~flame/laff/pfhp/LAFF-On-PfHP.pdf)
by Robert van de Geijn, Margaret Myers, and Devangi Parikh. It adapts the FLAME/BLIS
(GotoBLAS) progression through loop ordering, micro-kernels, cache blocking, packing, and
multithreading into an implementation and review workflow rather than reproducing the book.

The general C++ build, dependency, testing, quality, boundary, component, and dataflow guidance is
also informed by [`olibartfast/rfdetr_inference`](https://github.com/olibartfast/rfdetr_inference),
with project-specific names and commands removed so the practices apply across C++17/20/23
libraries and applications.

The C++ project-layout skill synthesizes physical-design conventions from the
[Pitchfork Layout](https://github.com/vector-of-bool/pitchfork),
[P1204R0 Canonical Project Structure](https://www.open-std.org/jtc1/sc22/wg21/docs/papers/2018/p1204r0.html),
and the [LLVM directory layout](https://llvm.org/docs/GettingStarted.html#directory-layout), combined with
target-based CMake usage requirements. It treats these as defaults and rationale rather than a
universal standard, supporting Pitchfork's separated or merged header placement per library,
noting that `apps/` is a local convention, and recording source caveats in
[modernize-cpp-project-layout/references/sources.md](modernize-cpp-project-layout/references/sources.md).

The CUDA collection is based on
[Parallel Programming Pattern Fundamentals in CUDA](https://olibartfast.ninja/blog/cuda-parallel-programming-patterns.html)
and reconciled with current NVIDIA CUDA, CCCL, and Nsight documentation.

The AI coding workflow skill is based on
[AI Coding Workflows: From Cloud to Local](https://olibartfast.ninja/blog/ai-coding-workflows-cloud-to-local.html),
adapted into an agent skill rather than reproduced. It is based on and informed by the
DeepLearning.AI short course
[AI Coding Workflows: From Cloud to Local](https://www.deeplearning.ai/short-courses/ai-coding-workflows-from-cloud-to-local/)
and its [companion repository](https://github.com/https-deeplearning-ai/sc-ai-coding-workflows-files).

The AI-assisted teamwork skill is based on the DeepLearning.AI short course
[Adapting Teamwork for AI-Assisted Software Development](https://www.deeplearning.ai/courses/adapting-teamwork-for-ai-assisted-software-development),
built in partnership with Microsoft and taught by Adrián González Sánchez. It adapts the
course's six-factor evaluation framework, team patterns, decision-ownership models, and
bottleneck interventions into a review workflow rather than reproducing the course. It is
further informed by Andrew Ng's [The Batch, Issue 349](https://www.deeplearning.ai/the-batch/issue-349),
[WSJ reporting on human-AI pods](https://www.wsj.com/cio-journal/your-work-team-is-now-a-pod-and-your-co-workers-are-ai-agents-f51994f5),
[Forbes Technology Council's pod commentary](https://www.forbes.com/councils/forbestechcouncil/2025/12/30/how-ai-first-pod-structures-are-reshaping-traditional-hierarchies),
[GeekWire's report on Nadella's "managers of infinite minds"](https://www.geekwire.com/2026/satya-nadellas-new-metaphor-for-the-ai-age-we-are-becoming-managers-of-infinite-minds),
[Agentic Engineering's AI harness article](https://newsletter.agentengineering.co/p/ai-harness-for-software-engineering),
the [Claude Code team's code-review practice](https://claude.dev/blog/solving-code-review-at-anthropic),
and a practitioner guide to layering [TDD, BDD, ADD, SDD, and EDD](https://dev.to/iamyuvaraj/tdd-bdd-add-sdd-edd-which-do-you-actually-need-a-practical-guide-for-the-ai-era-3n45).
The book [Managing AI Projects](https://www.oreilly.com/library/view/managing-ai-projects/9798341641006)
by Malini Jain Runtasewee and Adrián González Sánchez is included as further reading. Links,
usage notes, and evidence caveats are recorded in
[adapt-ai-assisted-teamwork/references/sources.md](adapt-ai-assisted-teamwork/references/sources.md).

The agent platform audit skill operationalizes Katelyn Lesse's
[The new set of problems for engineers to solve](https://www.katelynlesse.com/blog/new-problems-for-engineers-to-solve)
into a review and hardening checklist, adapted rather than reproduced. It covers
bursty stateful infrastructure, delegated authorization, sandbox blast radius,
and observability with kill switches for persistent multi-agent systems.

The spec-driven development skill is based on
[AI Spec-Driven Development Workflow](https://olibartfast.ninja/blog/ai-spec-driven-development-workflow.html),
adapted into an agent skill rather than reproduced. It is also informed by the
DeepLearning.AI short course [Spec-Driven Development with Coding Agents](https://www.deeplearning.ai/short-courses/spec-driven-development-with-coding-agents/)
and its
[companion repository](https://github.com/https-deeplearning-ai/sc-spec-driven-development-files).

The development-methodology selection skill synthesizes a comparison of Demonstration-Driven,
Behavior-Driven, Prompt-Driven, Test-Driven, and Specification-Driven Development with
Yuvaraj's practitioner guide
[TDD, BDD, ADD, SDD, EDD: Which Do You Actually Need? A Practical Guide for the AI Era](https://dev.to/iamyuvaraj/tdd-bdd-add-sdd-edd-which-do-you-actually-need-a-practical-guide-for-the-ai-era-3n45)
(DEV Community, October 29, 2026), which adds Acceptance-Driven (ADD/ATDD) and Eval-Driven
Development. It treats the practices as complementary layers and records acronym and evidence
caveats in
[select-development-methodologies/references/sources.md](select-development-methodologies/references/sources.md).

The Gitflow workflow skill is based on
[Atlassian's Gitflow Workflow tutorial](https://www.atlassian.com/git/tutorials/comparing-workflows/gitflow-workflow),
adapted into operational guidance with explicit safety and verification gates. It retains
the tutorial's warning that Gitflow is a legacy workflow rather than a default for modern CI/CD.

The trunk-based development skill is based on
[Atlassian's Trunk-based development guide](https://www.atlassian.com/continuous-delivery/continuous-integration/trunk-based-development)
and the [Trunk Based Development site](https://trunkbaseddevelopment.com/) by Paul Hammant
and contributors, including its guidance on short-lived change branches, branch for release,
and release from trunk. It also draws on Toptal's
[Trunk-based Development vs. Git Flow](https://www.toptal.com/developers/software/trunk-based-development-git-flow)
for decision trade-offs and the GitHub Flow comparison. It adds authorization boundaries,
trunk-first backport rules, and explicit local/remote/deployed verification steps.

The Meta Horizon collection is based on Meta's
[LLM resources for AI](https://developers.meta.com/horizon/essentials/ai-solutions/) and routes
agents to the current LLM-optimized documentation and API indexes for each supported build path.

The OpenCode free-model skill is based on
[OpenCode Console models](https://opencode.ai/docs/console/models/) and live
reachability probes. Free-model terms, regional availability, and the catalog
change frequently, so the skill records a dated snapshot and requires
re-verification rather than pinning a permanent recommendation.

The local-model selection skill is based on the
[OpenEvals Local LLM Leaderboard](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard),
its methodology, and [`NielsRogge/harbor-hf-jobs`](https://github.com/NielsRogge/harbor-hf-jobs).
The leaderboard benchmarks specific quants, engines, and hardware configurations
on DeepSWE and Terminal-Bench, and its index is a preview that updates
frequently; the skill records a dated snapshot and requires live re-verification
rather than pinning a permanent recommendation.

Additional structural references:

- <https://github.com/nvidia/skills>
- <https://github.com/NVIDIA-AI-IOT/jetson-device-skills>
- <https://github.com/NVIDIA-AI-IOT/DeepStream_Coding_Agent>
