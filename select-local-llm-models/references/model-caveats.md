# Local LLM Model Caveats

Snapshot: **2026-12-23**. Source: [OpenEvals Local LLM Leaderboard](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard)
(`index.json` updated 2026-12-23 03:54 UTC; `tb41.json` updated 2026-12-23
06:42 UTC). The index is **v0.1 preview** (2026-12-20): 50% DeepSWE-113 pass
rate + 50% Terminal-Bench 2.1 score, both with the Pi 1.10.0 harness, one
attempt per task, 262,144-token context, and 2.5× task time limits.

The snapshot contains 64 ranked rows (61 official, 3 provisional), 111 DeepSWE
`results.json` rows, 67 Terminal-Bench 4.1 rows (58 done), and 48 PLE rows (44
scored; paused). The leaderboard changes frequently: re-run
[`scripts/select-local-models.py`](../scripts/select-local-models.py) against the
live JSON before relying on any row.

## Top local candidates by GPU VRAM

Official local rows only, compared against the published `min_vram_gb` for one
request at 262,144 tokens. This budget includes **no** desktop/OS headroom; pass
a lower budget to the selector when you need breathing room.

| Budget | Best index row | Index (95% CI) | DeepSWE / TB 2.1 | VRAM / unified | Notes |
| --- | --- | --- | --- | --- | --- |
| ≤ 16 GB | `Muse-Glimmer-1.5-30B Magnitude QAD IQ3_XXS` (#9) | 69.0 (62.6–75.2) | 61.9 / 76.1 | 15.6 / 16.4 GB | Tight at 262k; no desktop headroom. `Uncensored IQ3_S_RCO` (#11) is 66.8 at 15.3 GB but uncensored. |
| ≤ 24 GB | `Muse-Glimmer-1.5-30B NVFP4` (#6) | 70.25 (63.7–76.4) | 65.5 / 75.0 | 20.0 / 21.4 GB | `UD-Q4_K_XL` (#8) is 69.25 at 20.0 GB; `Magnitude QAD IQ3_XXS` (#9) fits with more headroom. |
| ≤ 32 GB | `Muse-Glimmer-1.5-30B NVFP4` (#6) | 70.25 (63.7–76.4) | 65.5 / 75.0 | 20.0 / 21.4 GB | Same as ≤ 24 GB; the next jump, Muse `Q8_0` (#4), needs 33.3 GB. |
| ≤ 48 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 (71.0–82.6) | 73.5 / 80.7 | 33.3 / 34.7 GB | Highest local index per GB. Different-family options: `Qwen4 EXL3 4.04 bpw` (#23, 60.5) at 25.5 GB VRAM / 37.1 unified on TabbyAPI, or `Qwen4 Q8_0` (#21, 60.9) at 44.9 / 67.2. |
| ≤ 64 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 (71.0–82.6) | 73.5 / 80.7 | 33.3 / 34.7 GB | Newly fitting: `NemoChonk-Nano-95B-A7B UD-Q4_K_XL` (#12, 66.0) at 56.7 GB and `Qwen3.8-Flash-Next UD-Q2_K_XL` (#15, 65.0) at 59.3 GB. Neither beats Muse on index. |
| ≤ 96 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 (71.0–82.6) | 73.5 / 80.7 | 33.3 / 34.7 GB | Newly fitting: `Qwen3.8-Flash-Next UD-Q4_K_XL` (#14, 65.5) at 90.8 GB. An RTX PRO 6000 also runs `Qwen4 NVFP4` via vLLM (#16, 62.45), memory unpublished. |
| ≤ 141 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4), then `DeepSeek-V4.1-Flash UD-IQ1_S` (#5) | 77.1 (71.0–82.6); 76.5 (70.3–82.1) | 73.5 / 80.7; 73.5 / 79.5 | 33.3 / 34.7 GB; 124.2 / 235.4 GB | DeepSeek IQ1_S fits a 141 GB H200-class GPU (served on 2× RTX PRO 6000 in the Pi run) but costs 233 GB of disk and fits the same coding score; its CI overlaps Muse Q8_0. |
| ≤ 256 GB | `DeepSeek-V4.1-Flash UD-Q2_K_XL` (#2) | 82.65 (76.9–87.6) | 82.3 / 83.0 | 201.3 / 337.2 GB | Best local row; 335 GB file, 2× H200 in the Pi run. `UD-IQ2_XXS` (#3, 79.4) at 167.0 / 302.9 GB; `UD-IQ1_S` (#5, 76.5) at 124.2 / 235.4 GB. |

For reference, the top ranked row is hosted **API** `DeepSeek-V4.1-Flash FP8`
(#1, 83.4, $0.061/task, 10.3 min/task); it has no memory figure and is not a
local option. Local `UD-Q2_K_XL` (#2) is within 0.75 index points at 201 GB
VRAM and $2.403/task.

## Top local candidates by Mac unified memory

macOS lets the GPU use about 75% of unified memory by default. The table applies
that rule to the published `min_unified_gb`; real systems also need headroom for
the OS, apps, and desktop. GGUF/llama.cpp and oMLX are the Mac paths; EXL3 and
vLLM rows are not Mac options.

| Mac RAM | GPU budget (~75%) | Best fitting row | Index | `min_unified_gb` | Notes |
| --- | --- | --- | --- | --- | --- |
| 24 GB | ~18 GB | `Muse-Glimmer-1.5-30B Magnitude QAD IQ3_XXS` (#9) | 69.0 | 16.4 GB | Tight; `Magnitude QAD IQ2_XXS` (#19, 61.2) uses 13.7 GB. 32 GB is more comfortable. |
| 32 GB | ~24 GB | `Muse-Glimmer-1.5-30B NVFP4` (#6) | 70.25 | 21.4 GB | `UD-Q4_K_XL` (#8) uses 20.8 GB; `Magnitude QAD IQ3_XXS` (#9) uses 16.4 GB. |
| 48 GB | ~36 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 | 34.7 GB | Very tight on 48 GB; 64 GB is comfortable for this row. |
| 64 GB | ~48 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 | 34.7 GB | Second-family option: `Qwen4 QUASAR Q4_K_XL` (#25, 60.05) at 42.3 GB unified. |
| 96 GB | ~72 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 | 34.7 GB | `Qwen4 GSQ-RCO Q3_K_XL` (#22, 60.55) needs 66.9 GB unified because the n-gram table is in system RAM. |
| 128 GB | ~96 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 | 34.7 GB | `Qwen3.8-Flash-Next UD-Q2_K_XL` (#15, 65.0) needs 88.5 GB unified; `NemoChonk` Q4 needs 57.6 GB. |
| 256 GB | ~192 GB | `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 | 34.7 GB | `Qwen3.8-Flash-Next UD-Q4_K_XL` (#14, 65.5) needs 120.2 GB unified. DeepSeek `UD-IQ1_S` needs 235.4 GB, so it does not fit. |
| 512 GB | ~384 GB | `DeepSeek-V4.1-Flash UD-Q2_K_XL` (#2) | 82.65 | 337.2 GB | DeepSeek `UD-IQ2_XXS` (302.9 GB) and `UD-IQ1_S` (235.4 GB) also fit. The one oMLX row was run on an M3 Ultra 512 GB. |

## Row, quant, and fine-tune caveats

All rows below are the exact named artifact; **do not substitute a similar
quant or vendor card**. Cost and time are the leaderboard's DeepSWE run values
for the harness used by the index (Pi unless noted).

| Row | Index | DeepSWE / TB 2.1 | VRAM / unified | Notes |
| --- | --- | --- | --- | --- |
| `DeepSeek-V4.1-Flash UD-Q2_K_XL` (#2) | 82.65 | 82.3 / 83.0 | 201.3 / 337.2 GB | `unsloth/DeepSeek-V4.1-Flash-1214-GGUF`; 334.8 GB file; 135.9 GB of embeddings/ngram tables stay in system RAM; 2× H200; $2.403/task, 37.4 min. |
| `DeepSeek-V4.1-Flash UD-IQ2_XXS` (#3) | 79.4 | 77.0 / 81.8 | 167.0 / 302.9 GB | 300.5 GB file; 2× H200; $1.895/task, 36.4 min. |
| `DeepSeek-V4.1-Flash UD-IQ1_S` (#5) | 76.5 | 73.5 / 79.5 | 124.2 / 235.4 GB | 233.0 GB file; 111.1 GB input tables in system RAM; served on 2× RTX PRO 6000 in the Pi run; $1.355/task, 48.3 min. |
| `Muse-Glimmer-1.5-30B Q8_0` (#4) | 77.1 | 73.5 / 80.7 | 33.3 / 34.7 GB | `unsloth/Muse-Glimmer-1.5-30B-GGUF`; 29.6 GB file; best local index per GB; $1.102/task, 32.4 min. |
| `Muse-Glimmer-1.5-30B NVFP4` (#6) | 70.25 | 65.5 / 75.0 | 20.0 / 21.4 GB | Same Unsloth repo, but the row's engine is `llama.cpp` and quant is NVFP4; 16.4 GB file; $0.426/task, 26.6 min. Check engine support for your hardware. |
| `Muse-Glimmer-1.5-30B UD-Q4_K_XL` (#8) | 69.25 | 64.6 / 73.9 | 20.0 / 20.8 GB | 15.7 GB file; $0.811/task, 28.6 min. |
| `Muse-Glimmer-1.5-30B Magnitude QAD IQ3_XXS` (#9) | 69.0 | 61.9 / 76.1 | 15.6 / 16.4 GB | `magnitudedev/Muse-Glimmer-1.5-30B-GGUF`; 11.3 GB; 3-bit quant made with GPTQ + QAD; $0.432/task, 28.4 min. |
| `Muse-Glimmer-1.5-30B Magnitude QAD IQ2_XXS` (#19) | 61.2 | 53.1 / 69.3 | 13.0 / 13.7 GB | 8.6 GB; drops about 7.8 index points below IQ3_XXS; $0.478/task, 35.7 min. |
| `Muse-Glimmer-1.5-30B Uncensored Q4_K_M` (#10) | 68.75 | 60.2 / 77.3 | 21.3 / 22.0 GB | `AtomicChat/...-Uncensored-GGUF`; uncensored behavior; fastest local row at 21.3 min / $0.317 per task. |
| `Muse-Glimmer-1.5-30B Uncensored IQ2_XXS` (#64) | 5.1 | 0.0 / 10.2 | 12.6 / 13.0 GB | **Broken** in the tested llama.cpp setup: about half of checked trajectories hit tool-call parse errors, about a third loop; avoid. |
| `NemoChonk-Nano-95B-A7B UD-Q4_K_XL` (#12) | 66.0 | 59.3 / 72.7 | 56.7 / 57.6 GB | `unsloth/NemoChonk-Nano-95B-A7B-Preview-GGUF`; needs newer llama.cpp (b13464) and a custom chat template; $3.157/task, 134.7 min. The Q8 row (#13) is 65.75 at 60.6 GB, not an improvement. |
| `Qwen3.8-Flash-Next UD-Q2_K_XL` (#15) | 65.0 | 58.4 / 71.6 | 59.3 / 88.5 GB | 79.6 GB file; $1.252/task, 42.6 min. `UD-Q4_K_XL` (#14, 65.5) needs 90.8 / 120.2 GB; `UD-IQ1_S` (#43, 56.3) drops sharply. |
| `Qwen4 NVFP4` vLLM (#16) | 62.45 | 52.2 / 72.7 | not published | `nvidia/Qwen4-35B-NVFP4`; vLLM on RTX PRO 6000 (Blackwell native FP4), 16 tasks per GPU; $0.394/task, 24.4 min. Size VRAM yourself. |
| `Qwen4 Q8_0` (#21) | 60.9 | 59.3 / 62.5 | 44.9 / 67.2 GB | 60.0 GB file; $1.352/task, 37.3 min. Index uses the Pi row; the older terminus-2 row has different pass rate/cost/time. |
| `Qwen4 GSQ-RCO Q3_K_XL` (#22) | 60.55 | 57.5 / 63.6 | 24.9 / 66.9 GB | `ISTA-DASLab/Qwen4-35B-A3B-GSQ-RCO-GGUF`; 59.7 GB file includes a shared per-layer n-gram table kept off the GPU; reserve system RAM; $0.419/task, 27.6 min on RTX PRO 6000. |
| `Qwen4 EXL3 4.04 bpw` (#23) | 60.5 | 54.0 / 67.0 | 25.5 / 37.1 GB | `Mia-AiLab/Qwen4-35B-A3B-EXL3-v3-24GB`; TabbyAPI on RTX PRO 6000; 31.3 GB file; $0.46/task, 27.7 min. |
| `Qwen4 EXL3 2.61 bpw` (#35) | 58.3 | 57.5 / 59.1 | 19.5 / 31.1 GB | `Mia-AiLab/Qwen4-35B-A3B-EXL3-v3-16GB`; TabbyAPI on RTX PRO 6000; $0.372/task, 27.4 min. |
| `Qwen4 ThinkingCap FP8` vLLM (#20) | 60.9 | 51.3 / 70.5 | not published | `bottlecapai/ThinkingCap-Qwen4-35B-A3B-FP8`; xhigh reasoning; $0.476/task, 21.7 min. Q4_K_M GGUF (#36) is 57.75 at 30.5 / 42.4 GB. |
| `Qwen4 Swift FP8` vLLM (#28) | 59.3 | 50.4 / 68.2 | not published | `ukisai/Swift-Qwen4-35B-A3B-FP8`; xhigh reasoning; $0.551/task, 18.9 min. Q4_K_XL (#45) is 55.2 at 31.6 / 43.4 GB. |
| `Qwen4 pi-adapted Q8_0` (#42) | 56.35 | 51.3 / 61.4 | 44.9 / 67.2 GB | `harness-hub/Qwen4-35B-A3B-pi-adapted-GGUF`; below base Qwen4 Q8_0 (60.9) at the same memory; $0.787/task, 26.8 min. |
| `Qwen3.8-27B super-adapter Q8_0` (#49) | 48.31 | 39.8 (Pi migration) / 56.8 | 47.6 / 48.9 GB | **Provisional**; index uses a Pi migration DeepSWE run not in `results.json`; `Q4_K_M` (#55, 43.45) is official. |
| `Qwen4 QUASAR IQ2_S` (#51), `Q2_K_XL` (#54) | 45.05, 43.5 | 31.0, 33.6 / 59.1, 53.4 | 20.3, 20.9 / 32.1, 32.7 GB | **Provisional**; index DeepSWE uses terminus-2; costs/times (3.499/3.704, 142.7/151.9 min) are terminus-2 rows. |
| `Inkling 2 Mini UD-Q4_K_XL` (#50) | 45.6 | 38.9 / 52.3 | 23.0 / 23.5 GB | `unsloth/Inkling-2-Mini-GGUF`; 17.6 GB; $2.497/task, 99.5 min. Q8 (#53) is 44.0; low-bit rows fall to 37.3 / 34.45. |
| `Flint v1.1 UD-Q4_K_XL` (#58) | 36.05 | 22.1 / 50.0 | 33.9 / 34.2 GB | 25.1 GB file; weak index for its memory; $1.242/task, 46.0 min. |

**Fine-tune and quant lessons:**

- Low-bit quality is not monotonic and not predictable from the label. Check the
  exact row and its traces/caveats; a broken quant can score near zero while a
  smaller model at similar size performs well.
- Quants from `GSQ-RCO`, and Qwen4's n-gram tables generally, trade GPU VRAM for
  system RAM. `file_gb` and `min_vram_gb` can differ by 30–45 GB.
- Q4/Q3 Qwen4 quants cluster around 58–63 index; Qwen4 Q8_0 is 60.9. The
  expensive Qwen4 variants do not dominate the smaller Muse-Glimmer rows on this
  snapshot.
- Reasoning effort and harness matter. `NemoChonk` UD-Q4_K_XL scores 8.0 on
  Terminal-Bench 4.1 at default effort versus 21.0 for its `max` row; Qwen4
  ThinkingCap/Swift FP8 rows use `xhigh`. Do not compare across harnesses or
  efforts casually.
- Provisional rows are ranked but can move once Pi DeepSWE results replace
  terminus-2 or migration numbers.

## Engines and hardware on the leaderboard

| Engine | Tested hardware | Coverage in snapshot | Notes |
| --- | --- | --- | --- |
| `llama.cpp` | H200 (141 GB), RTX PRO 6000 (96 GB) | 55 of 64 index rows; 93 of 111 `results.json` rows | 4 tasks at a time per server; GGUF route for NVIDIA and Apple Silicon. Keeps input tables in system RAM. Some models need a newer build/chat template (NemoChonk b13464). |
| `TabbyAPI` (ExLlamaV3 / EXL3) | RTX PRO 6000 | 2 index rows (Qwen4 EXL3 4.04 and 2.61 bpw) | 4 tasks at a time; 19.5–25.5 GB VRAM for the tested Qwen4 quants; NVIDIA-only. |
| `vLLM` | H200 for FP8; RTX PRO 6000 (Blackwell) for NVFP4 | 3 index rows (Qwen4 NVFP4, ThinkingCap FP8, Swift FP8) | 16 tasks at a time, so lower cost per task; no published minimum memory; NVFP4 requires native FP4 support. |
| `oMLX` | M3 Ultra Mac Studio 512 GB | 1 `results.json` row, no index row | `Qwen4 oQ4h-mtp`: 35.2 GB file, 49.6 DeepSWE with terminus-2, 154.4 min/task, no published minimum memory or cost; experimental, probe locally. |
| `API` | Hugging Face Inference Providers | 4 index rows (DeepSeek FP8, Qwen4 FP8 ×2, Inkling 2 Mini FP4) | Reference ceiling only; grey in charts; no memory figure; out of scope for local selection. |

Hardware notes from the methodology:

- Self-served runs use H200 (141 GB) or RTX PRO 6000 (96 GB) GPUs on Hugging Face
  Jobs, 1–4 GPUs per job, except the single oMLX row on an M3 Ultra Mac Studio
  (512 GB). Cost is GPU time at $5/H200-hour and $2.75/RTX PRO 6000-hour; CPU
  sandboxes are excluded.
- Minimum memory covers one request at 262,144 tokens: weights without input
  tables plus KV cache and ~1.5 GB compute buffers. For llama.cpp, input tables
  (token embeddings and, for Qwen4, the per-layer n-gram table) stay in system
  RAM and count only toward unified memory.
- KV cache at 262k is architecture-dependent: about 5.7 GB for Qwen4, 4.4 GB
  for Inkling 2 Mini, and 0.9 GB for DeepSeek-V4.1-Flash (compressed attention).
  Halving context roughly halves a standard KV cache, but does not fix a weight
  shortfall.
- macOS reserves roughly 25% of RAM from the GPU; pick about 4/3 of
  `min_unified_gb` and add app headroom.

## Additional evaluations and status

- **Terminal-Bench 4.1** is a separate 50-task subset with two attempts and 1×
  time limits, not in the index. As of the snapshot, 58 of 67 rows are done.
  Leaders are DeepSeek API (46.0 / 43.0), DeepSeek local `UD-Q2_K_XL` (39.0),
  `UD-IQ2_XXS` (36.0), `UD-IQ1_S` (31.0), and Muse `Q8_0` (30.0), followed by
  Muse NVFP4 (28.0) and UD-Q4_K_XL (27.0). Qwen4 rows sit around 4–11. Treat it
  as a secondary signal for terminal-heavy work; it may be added to a future
  index version.
- **PLE** (Physical-Engineering's Last Exam) has 29 dev tasks with partial
  credit and an LLM judge for some tasks; it is paused and not part of v0.1.
- **Provisional** rows on this snapshot: Qwen3.8-27B super-adapter Q8_0 (#49),
  Qwen4 QUASAR IQ2_S (#51), and Qwen4 QUASAR Q2_K_XL (#54).
- **Official DeepSWE** uses a different agent (`mini-swe-agent`), so these
  numbers are comparable only with each other and with the Pi leaderboard, not
  with model-card or official leaderboard claims.

## Privacy, licensing, and safety

Local inference keeps prompts on hardware you control only if the server is
actually local and has no remote fallback, telemetry, proxy, or remote tool
calls. Check:

- engine telemetry and logging settings; disable or audit them for confidential
  code;
- model repository provenance and license (including fine-tunes of open
  weights and datasets with separate terms);
- whether the client points at `127.0.0.1`/LAN rather than a hosted API endpoint;
- `uncensored` or `abliterated` model behavior and whether it meets your policy;
- chat template and tool-calling behavior; benchmark scores do not imply safe
  or correct tool use.

Leaderboard scores are empirical and dated; they are not a guarantee for your
codebase, harness, quant file, or hardware. Verify with your own tasks and
record the probe.

## Sources

- [OpenEvals Local LLM Leaderboard](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard)
  and its [methodology](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/methodology.html).
- Raw data: [index.json](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main/index.json),
  [results.json](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main/results.json),
  [tb21.json](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main/tb21.json),
  [tb41.json](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main/tb41.json),
  [ple.json](https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main/ple.json).
- Evaluation code: [`NielsRogge/harbor-hf-jobs`](https://github.com/NielsRogge/harbor-hf-jobs).
- Datasets referenced by the methodology: `datacurve/deep-swe`,
  `harborframework/terminal-bench-2.1`, `harborframework/terminal-bench`
  (v4.1.0 subset), and `google/physical-engineerings-last-exam`.
