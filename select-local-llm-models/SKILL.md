---
name: select-local-llm-models
description: Select, size, and verify local LLM models, quants, and inference engines for agent roles against hardware memory budgets and the OpenEvals Local LLM Leaderboard. Use when choosing GGUF, EXL3, FP8, or NVFP4 models to run locally, fitting a model to GPU VRAM or Mac unified memory at a target context, comparing quants or fine-tunes on DeepSWE and Terminal-Bench, or configuring llama.cpp, TabbyAPI, vLLM, or oMLX for coding agents.
---

# Select Local LLM Models

A local model choice is not one name; it is an artifact (specific weights and
quant), an inference engine, a context length, and a machine. The OpenEvals
Local LLM Leaderboard benchmarks that whole row with the same agent harness and
budget, so select by row, not by model name, parameter count, or vendor card.

## Boundary

This skill covers models served on your own hardware:

- **llama.cpp / GGUF**: NVIDIA GPUs, Apple Silicon, CPU, or mixed offload
- **TabbyAPI / ExLlamaV3 / EXL3**: NVIDIA GPUs
- **vLLM / FP8 or NVFP4**: datacenter or Blackwell GPUs; FP4 support is
  architecture-specific
- **oMLX**: Apple Silicon Macs (limited leaderboard coverage)
- **Any OpenAI-compatible local endpoint** (llama.cpp, vLLM, TabbyAPI, Ollama,
  LM Studio, and similar)

Hosted API rows on the leaderboard are reference ceilings only; use
`select-opencode-free-models` for hosted or free models. Model licenses,
downloads, and local data handling remain your responsibility. The leaderboard
is a v0.1 preview and changes without notice; every table in `references/` is a
dated snapshot, not a contract.

## Workflow

1. Classify the work and constraints.
2. Read the current leaderboard.
3. Size the row against hardware and context.
4. Shortlist and compare rows.
5. Assign roles and fallbacks.
6. Pin, probe, and record.

### 1. Classify the work and constraints

Capture these before selecting a model:

- **Role:** architect/planner, orchestrator, implementer, reviewer, or explorer.
- **Hardware:** GPU model and total VRAM, or Mac chip and unified RAM; CPU,
  system RAM, free disk, display overhead, and allowed concurrency.
- **Context:** target prompt plus output context. Leaderboard memory figures are
  for one request at **262,144 tokens**; a shorter context uses less KV cache,
  but the saving depends on the architecture.
- **Engine:** prefer llama.cpp for GGUF on consumer NVIDIA and Apple Silicon;
  TabbyAPI for EXL3 on NVIDIA; vLLM for FP8/NVFP4 with datacenter or Blackwell
  GPUs and higher concurrency; oMLX or llama.cpp on Macs.
- **Speed and budget:** `results.json` reports `agent_minutes` and
  `cost_per_task`. Costs use the leaderboard's rental basis ($5/H200-hour,
  $2.75/RTX PRO 6000-hour), so use them for relative comparison, not your
  electricity bill.
- **Privacy and policy:** local keeps prompts on the machine, but check engine
  telemetry, local proxies, remote tools or embeddings, model license, and log
  retention. `uncensored` or `abliterated` fine-tunes change safety behavior and
  are not a privacy feature.
- **Independence:** when a second opinion matters, the reviewer's base model
  should differ from the implementer's; two fine-tunes of `Qwen4-35B-A3B` are
  the same base family.

### 2. Read the current leaderboard

- **Leaderboard:** <https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard>
- **Methodology:** <https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/methodology.html>
- **Raw data:** append `/resolve/main/<file>` to the Space URL for
  `index.json`, `results.json`, `tb21.json`, `tb41.json`, and `ple.json`.

| File | Contents |
| --- | --- |
| `index.json` | 64 ranked rows: model, status, index, 95% CI, DeepSWE, TB 2.1, rank |
| `results.json` | DeepSWE rows with repo, quant, engine, harness, memory, pass rate, cost, time, tokens |
| `tb21.json` | Terminal-Bench 2.1 rows with engine, quant, family, base model, repo, score |
| `tb41.json` | Additional Terminal-Bench 4.1 subset; not part of the index |
| `ple.json` | Physical-Engineering's Last Exam; paused and not part of v0.1 |

**Index rules and caveats:**

- `index = 0.5 × DeepSWE + 0.5 × Terminal-Bench 2.1` in v0.1 preview
  (2026-12-20); weights and benchmarks may change before v1.0.
- DeepSWE has 113 coding tasks graded by hidden tests, with no agent internet.
  Terminal-Bench 2.1 scores 88 of 89 tasks (`install-windows-3.11` is excluded
  for every run); the agent has filtered internet.
- Both use the **Pi 1.10.0** harness, a 262,144-token context with automatic
  compaction, one attempt per task, default reasoning effort unless the row says
  otherwise, and 2.5× task time limits.
- Tasks without a reward score 0. Infrastructure failures are rerun once.
  Minimum coverage is 85/88 for TB 2.1 and 110/113 for DeepSWE.
- **Official** rows use a Pi DeepSWE run and Pi TB 2.1. **Provisional** rows use
  a Pi migration run or the older terminus-2 DeepSWE score; their index will
  change. The 2026-12-23 snapshot has 61 official and 3 provisional rows.
- Index intervals are 95% intervals. Runs share tasks, so overlapping intervals
  do not prove a tie; use the paired bootstrap in
  [`harbor-hf-jobs`](https://github.com/NielsRogge/harbor-hf-jobs) for serious
  pairwise comparisons.
- Do not compare these DeepSWE numbers with the official DeepSWE leaderboard
  (different agent) or with model-card claims.
- Terminal-Bench 4.1 is an additional leaderboard over a fixed 50-task subset
  with two attempts and 1× time limits. It is not in the index yet. PLE is
  paused and excluded.

Use the bundled selector to fetch, join, filter, and rank the current files:

```sh
# Best official local rows whose minimum fits in 24 GB of VRAM, coding-first
python3 scripts/select-local-models.py --memory 24 --memory-kind vram --role implementer

# Mac unified memory, reviewers from a different base family
python3 scripts/select-local-models.py --memory 48 --memory-kind unified \
  --role reviewer --exclude-base-family Muse-Glimmer-1.5-30B

# Show more rows, or work from cached JSON
python3 scripts/select-local-models.py --memory 24 --top 15
python3 scripts/select-local-models.py --data-dir /path/to/cache --offline
```

The script hides provisional and API rows by default; pass
`--include-provisional` or `--include-api` to see them. Memory filtering
matches the leaderboard's published minimum, so pass a conservative budget when
you need headroom (see step 3).

### 3. Size the row against hardware and context

| Field | Meaning | Use |
| --- | --- | --- |
| `file_gb` | Download/disk size of the quant file or repo; can include off-GPU tables | Provision disk and RAM; **not** a VRAM estimate |
| `min_vram_gb` | Weights on GPU (without input tables) + KV cache at 262,144 tokens + ~1.5 GB buffers | Single-request GPU floor |
| `min_unified_gb` | Same plus input tables llama.cpp keeps in system RAM | Memory floor for unified-memory Macs |
| `null` | API and vLLM rows do not publish minimum memory | Size manually from weights, KV cache, and engine overhead |

**Headroom rules:**

- The published number is one request at full context plus compute buffers. It
  excludes the desktop, OS, CUDA context, other apps, and extra request slots.
  Treat it as a floor: keep roughly 10–15% VRAM free. For example, a row with
  `min_vram_gb = 15.6` is a tight 16 GB fit at 262k context; budget a lower
  context or a smaller quant unless you can measure it.
- **Macs:** macOS lets the GPU use about 75% of unified memory by default. Pick
  a Mac with at least ~4/3 of `min_unified_gb` plus headroom for the OS and
  apps. A 16.4 GB row suggests 24 GB minimum and 32 GB comfortable; a 34.7 GB
  row suggests 48 GB minimum and 64 GB comfortable.
- **Concurrency:** weights are shared, but KV cache is per active request. Add
  cache for each extra long-context slot, or reduce context/concurrency.
- **Shorter context:** halving the context to 131k roughly halves the KV cache on
  standard attention; sliding-window, compressed-attention, and GQA models can
  behave differently. KV cache may be small relative to weights (for example
  about 5.7 GB for Qwen4 at 262k versus 4.4 GB for Inkling 2 Mini and 0.9 GB for
  DeepSeek-V4.1-Flash), so dropping context does not fix a large weight shortfall.
- **vLLM / NVFP4:** vLLM rows have no published memory figure. Reserve weights
  plus KV cache plus engine overhead yourself; NVFP4 needs Blackwell hardware
  for native FP4 support.

Inspect the machine before choosing:

```sh
# NVIDIA
nvidia-smi --query-gpu=name,memory.total,memory.used,driver_version --format=csv

# macOS hardware and RAM
system_profiler SPHardwareDataType | grep -E 'Model Name|Chip|Memory'
sysctl -n hw.memsize   # bytes

# Linux CPU / RAM / disk
lscpu | grep -E 'Model name|^CPU\(s\)' ; free -h ; df -h .
```

### 4. Shortlist and compare rows

Filter first, then rank:

- **Memory and engine:** `--memory`, `--memory-kind vram|unified`, `--engine`.
- **Status:** official rows by default; check provisional rows separately.
- **Quality signal:** `--min-index` for a floor; role sorting for primary
  capability. Use DeepSWE for coding-heavy implementation, TB 2.1 for terminal
  and general agentic work, and TB 4.1 only as a secondary signal.
- **Independence:** use `--exclude-base-family` when picking a reviewer or a
  second-family fallback.
- **Fine-tunes and quants:** compare the exact row. Higher bit width is not
  monotonic, and a fine-tune is not automatically better. On the snapshot:
  - Muse-Glimmer 1.5 Q8_0 ranks 4th overall (3rd among local rows) at 77.1
    index with 33.3 GB VRAM; its NVFP4 and UD-Q4_K_XL rows score 70.25 and
    69.25 at 20 GB.
  - Magnitude QAD IQ3_XXS reaches 69.0 at 15.6 GB, while the Uncensored IQ2_XXS
    row is broken (5.1 index, no DeepSWE pass) due to tool-call parse failures
    and loops in the tested llama.cpp setup.
  - Qwen4 GSQ-RCO file sizes include a large shared n-gram table; VRAM is much
    lower than the file size, but system RAM must hold the table. DeepSeek-V4.1
    keeps 111–136 GB of input/ngram tables in system RAM.
  - Qwen4 EXL3 4.04 bpw scores 60.5 at 25.5 GB VRAM / 37.1 GB unified; the
    2.61 bpw row scores 58.3 at 19.5 GB VRAM / 31.1 GB unified on TabbyAPI.
  - Fine-tunes vary: Qwen4 ThinkingCap FP8 (vLLM) 60.9, Swift FP8 59.3,
    QUASAR Q4_K_XL 60.05, while the pi-adapted Q8_0 is 56.35 versus base Qwen4
    Q8_0 at 60.9. NemoChonk-Nano-95B-A7B needs a newer llama.cpp build
    (b13464 in the snapshot) and a custom chat template.
  - Provisional rows on the snapshot are Qwen3.8-27B super-adapter Q8_0 and
    Qwen4 QUASAR IQ2_S/Q2_K_XL; do not treat their rank as settled.

See [references/model-caveats.md](references/model-caveats.md) for the dated
snapshot, memory-tier shortlists, and per-family caveats.

### 5. Assign roles and fallbacks

| Role | Primary signal | Prefer | Reason |
| --- | --- | --- | --- |
| Architect, planner | index | Strongest reasoning within memory; high reasoning effort | Design quality drives downstream work |
| Orchestrator | index | Reliable instruction-follower with headroom | Coordination, no heavy edits |
| Implementer | DeepSWE | Highest coding row that fits with headroom | Correctness and iteration speed |
| Reviewer | index | Different base family from the implementer | Independent failure modes |
| Explorer | agent_minutes/cost | Fast, low-cost row with acceptable index | High volume, low stakes |

Candidate patterns from the 2026-12-23 snapshot, to be re-verified:

- **Single GPU up to 48 GB:** implementer `Muse-Glimmer-1.5-30B Q8_0`
  (rank 4, 77.1, 33.3 GB VRAM) when it fits; otherwise
  `Muse-Glimmer-1.5-30B NVFP4` or `UD-Q4_K_XL` (20 GB), or
  `Magnitude QAD IQ3_XXS` (15.6 GB). For a different base family, pair with
  `Qwen4 Q8_0` (44.9 GB), `Qwen4 GSQ-RCO Q3_K_XL` (24.9 GB VRAM, large system
  RAM table), or `Qwen4 EXL3 4.04 bpw` (25.5 GB VRAM on TabbyAPI).
- **Large NVIDIA server:** `DeepSeek-V4.1-Flash UD-IQ1_S` (rank 5, 76.5,
  124.2 GB total VRAM; the Pi run used 2× RTX PRO 6000); `UD-IQ2_XXS` (167 GB)
  or `UD-Q2_K_XL` (201.3 GB, 82.65) across two H200s. Pair with a different
  family such as Muse-Glimmer or NemoChonk for review rather than assigning
  every role to DeepSeek.
- **Mac unified memory:** GGUF via llama.cpp is the best-covered path; apply
  the 4/3 RAM rule. `oMLX` has one leaderboard row (`Qwen4 oQ4h-mtp`, 49.6
  DeepSWE with terminus-2 on an M3 Ultra 512 GB) but no index row, so treat it
  as experimental and verify locally.
- **Throughput-oriented explorer:** `Muse-Glimmer-1.5-30B Uncensored Q4_K_M`
  (21.3 min, $0.317/task) is fast but uncensored; policy-safe alternatives
  include `Qwen4 GSQ-RCO Q3_K_XL` (27.6 min, $0.419), `Qwen4 EXL3 2.61 bpw`
  (27.4 min, $0.372 on RTX PRO 6000), or `Qwen4 NVFP4` via vLLM (24.4 min,
  $0.394; memory unpublished).

**Fallbacks stay in the same privacy and independence class:**

- Muse-Glimmer: `Q8_0` → `UD-Q4_K_XL` → `Magnitude QAD IQ3_XXS`. Do not fall
  back to the broken `Uncensored IQ2_XXS` row.
- DeepSeek-V4.1-Flash: `UD-Q2_K_XL` (201.3 GB VRAM) → `UD-IQ2_XXS` (167 GB) →
  `UD-IQ1_S` (124.2 GB); index 82.65 → 79.4 → 76.5.
- Qwen4: `Q8_0` → `GSQ-RCO Q3_K_XL` / `EXL3 4.04 bpw` → `EXL3 2.61 bpw` /
  `UD-Q2_K_XL`. These share a base family, so swap families when review
  independence matters more than staying on one engine.

Keep the engine, chat template, and context settings consistent across a
fallback chain when possible. A quant or engine change invalidates the probe.

### 6. Pin, probe, and record

Pin the exact artifact and serving configuration:

- repo, quant filename, and revision/commit; engine and build/version;
- chat template and tool-call format; sampling parameters and reasoning effort;
- context window, max output tokens, concurrency/slots;
- multi-GPU or offload layout, and whether input tables live in system RAM.

Verify the local endpoint, including tool calling and long context:

```sh
# Generic OpenAI-compatible server; adjust the base URL and port
LOCAL_BASE_URL=http://127.0.0.1:8080/v1 \
  ./scripts/probe-local-endpoint.sh <model-id>

# Common local endpoints: llama.cpp 8080, vLLM 8000, TabbyAPI 5000,
# Ollama 11434, LM Studio 1234 (all under /v1 unless your config differs).
```

Then confirm with a real task: check memory during a 262k-token request,
measure generated tokens per second and task time, call the tools your agent
uses, and verify the server is genuinely local (loopback/LAN, no hosted API
fallback or telemetry).

Record the result beside the agent config using the template in
[references/verification.md](references/verification.md). Re-verify:

- before a long or expensive run;
- when `index.json` or the Space updates (the snapshot's index metadata carries
  an `updated` timestamp);
- after a new quant, fine-tune, engine build, or chat template;
- after an OOM, tool-call failure, timeout, or quality regression;
- when context length, concurrency, or GPU layout changes.

## Failure handling

| Symptom | Likely cause | Action |
| --- | --- | --- |
| OOM at load | Minimum memory is a single-request floor with no desktop/other apps headroom | Reduce quant or context, free VRAM/RAM, or move to multi-GPU; do not rely on swap |
| OOM after the prompt grows | KV cache at full context, concurrency, or long output | Lower context/max output or concurrency; enable engine KV quantization only if you accept its quality effect; re-measure |
| Very slow generation | Layers on CPU, unsupported quant kernels, or large MoE offload | Check GPU offload and engine build; compare `agent_minutes` rows; use a smaller/faster row |
| Invalid tool calls or loops | Chat template/tool parser mismatch or a broken quant | Update engine, enable the model's template, test tools explicitly, and switch quant if needed |
| Quality far below leaderboard | Wrong repo/revision/quant, reasoning effort, sampling, or context truncation | Re-pin the exact row and settings; rerun the task; check the row's harness and status |
| Row disappears or provisional rank changes | Leaderboard refresh, deprecation, or migration to Pi | Re-run the selector against fresh JSON and update the fallback |
| Quant does not fit any engine | NVFP4 on non-Blackwell, EXL3 on Apple Silicon | Use a GGUF route with llama.cpp or a supported precision |
| Family absent from the leaderboard | New/untested model or no memory report | Size manually and benchmark locally; do not infer memory from file size or parameter count |

## Anti-patterns

- Selecting by parameter count, model name, or vendor benchmark instead of the
  exact leaderboard row.
- Comparing leaderboard DeepSWE scores with the official mini-swe-agent
  DeepSWE leaderboard or model-card numbers.
- Treating `file_gb` as the VRAM requirement, or ignoring the n-gram tables kept
  in system RAM.
- Using `min_vram_gb` at 262k context as a guarantee on a card with no headroom.
- Forgetting macOS's ~75% unified-memory limit when sizing a Mac.
- Counting API or vLLM rows as if they have a published memory floor.
- Using provisional rows as settled results or choosing a 1–2 bit quant without
  checking its exact row (for example, a broken low-bit row).
- Assuming local means risk-free: telemetry, remote tools, licenses, and
  uncensored fine-tunes still matter.
- Hardcoding one model or engine with no same-class fallback.
- Treating two fine-tunes of the same base model as independent reviewers.

## References

- [references/model-caveats.md](references/model-caveats.md): dated snapshot of
  the Local AI Intelligence Index, memory-tier shortlists, quant/fine-tune
  caveats, engines, and sources.
- [references/verification.md](references/verification.md): fetch and filter
  commands, hardware checks, endpoint probes, recording template, and
  re-verification triggers.
- [scripts/select-local-models.py](scripts/select-local-models.py): download,
  cache, join, filter, and rank leaderboard rows by memory, engine, and role.
- [scripts/probe-local-endpoint.sh](scripts/probe-local-endpoint.sh): verify a
  local OpenAI-compatible endpoint, chat completion, and tool call.
