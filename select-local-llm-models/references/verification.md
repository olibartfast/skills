# Verify Local Models

## Fetch the current leaderboard

```sh
# Fetch all raw files (the selector only needs index.json, tb21.json, results.json)
mkdir -p /tmp/opencode/local-llm-leaderboard
base="https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard/resolve/main"
for f in index.json results.json tb21.json tb41.json ple.json; do
  curl -sSL "$base/$f" -o "/tmp/opencode/local-llm-leaderboard/$f"
done

# Check the snapshot timestamp and row counts
python3 - <<'PY'
import json
from pathlib import Path
d = Path("/tmp/opencode/local-llm-leaderboard")
idx = json.loads((d / "index.json").read_text())
print({m["label"]: m["value"] for m in idx["meta"] if m["label"] in ("updated", "definition")})
print("ranked rows:", len(idx["rows"]))
PY
```

The selector caches those files in `~/.cache/local-llm-leaderboard` for 6 hours
and downloads fresh copies when the cache is stale or `--refresh` is passed:

```sh
# 24 GB GPU, coding-first
./scripts/select-local-models.py --memory 24 --memory-kind vram --role implementer

# Mac unified memory with the 75% rule applied manually (32 GB * 0.75 = 24 GB)
./scripts/select-local-models.py --memory 24 --memory-kind unified --role reviewer

# A different base family than a Muse-Glimmer implementer
./scripts/select-local-models.py --memory 48 --memory-kind vram --role reviewer \
  --exclude-base-family Muse-Glimmer-1.5-30B

# See hidden provisional/API rows or vLLM rows with unpublished memory
./scripts/select-local-models.py --include-provisional --min-index 45
./scripts/select-local-models.py --include-api --top 5
./scripts/select-local-models.py --engine vLLM --top 5

# Offline, from JSON already on disk; JSON output for further filtering
./scripts/select-local-models.py --data-dir /tmp/opencode/local-llm-leaderboard \
  --offline --memory 24 --json
```

Important: the same model/quant can appear in `results.json` under both a Pi and
a terminus-2 run with different pass rates, cost, and time. Use
`index.json`'s `deepswe_model` to find the exact DeepSWE run used by the index.
The selector does this; if you query manually, check that field rather than
matching only the model name.

## Inspect the hardware

```sh
# NVIDIA: total and free VRAM, driver
nvidia-smi --query-gpu=name,memory.total,memory.used,memory.free,driver_version --format=csv

# Linux CPU, RAM, disk
lscpu | grep -E 'Model name|^CPU\(s\)' ; free -h ; df -h .

# macOS: chip, memory, model
system_profiler SPHardwareDataType | grep -E 'Model Name|Chip|Memory'
sysctl -n hw.memsize   # bytes
```

Budget conservatively:

- **GPU:** keep about 10–15% of total VRAM free for the desktop, OS, CUDA
  context, and other apps. On a 24 GB card, use a budget near 21–22 GB for the
  first filter, then confirm with a real load.
- **Mac:** the GPU can use about 75% of unified RAM by default. For a 32 GB Mac,
  budget about 24 GB; for 64 GB, about 48 GB. Leave extra room for apps and the
  model's system-RAM tables.
- **vLLM/API rows:** the selector excludes them when `--memory` is set because
  they have no published minimum memory. Size vLLM yourself (weights + KV cache
  at your context + engine overhead) and check GPU architecture for FP4.

## Start and probe a local endpoint

The examples below are illustrative; match the engine version, repo/quant tag,
context, GPU layers, and chat template to the row you selected.

```sh
# llama.cpp GGUF example (confirm the quant tag and flags for your build)
llama-server -hf unsloth/Muse-Glimmer-1.5-30B-GGUF:Q8_0 \
  -c 262144 --jinja --host 127.0.0.1 --port 8080

# vLLM example (FP4 requires native Blackwell support; size VRAM yourself)
vllm serve nvidia/Qwen4-35B-NVFP4 --max-model-len 262144 \
  --host 127.0.0.1 --port 8000
```

Common local base URLs: llama.cpp `http://127.0.0.1:8080/v1`, vLLM
`http://127.0.0.1:8000/v1`, TabbyAPI `http://127.0.0.1:5000/v1`, Ollama
`http://127.0.0.1:11434/v1`, LM Studio `http://127.0.0.1:1234/v1`. For
TabbyAPI, configure the EXL3 model and maximum sequence length in its config,
start it on the NVIDIA host, and use its `/v1` endpoint.

Run the bundled probe:

```sh
# Checks GET /models, a chat reply containing OK, and a get_time tool call
LOCAL_BASE_URL=http://127.0.0.1:8080/v1 \
  ./scripts/probe-local-endpoint.sh <model-id>

# Skip the tool-call check, use an API key, or allow more output tokens
PROBE_TOOL_CALLS=0 LOCAL_BASE_URL=http://127.0.0.1:8080/v1 \
  ./scripts/probe-local-endpoint.sh <model-id>
LOCAL_API_KEY=secret LOCAL_BASE_URL=http://127.0.0.1:8000/v1 \
  PROBE_MAX_TOKENS=256 ./scripts/probe-local-endpoint.sh <model-id>
```

Reasoning models may spend the whole small token budget on hidden reasoning;
raise `PROBE_MAX_TOKENS` to 256–512 before concluding that chat or tool calling
is broken. The probe exits 0 when models, chat, and (unless skipped) tool calls
succeed; 1 when chat or tool calling fails; 2 when the endpoint is unreachable
or `/models` is unusable.

Raw checks if you need to debug the server directly:

```sh
curl -s http://127.0.0.1:8080/v1/models
curl -s http://127.0.0.1:8080/v1/chat/completions \
  -H 'Content-Type: application/json' \
  -d '{"model":"<model-id>","messages":[{"role":"user","content":"Reply with exactly: OK"}],"temperature":0,"max_tokens":64}'
```

### Check long context and real memory

The leaderboard minimum memory is for one request at **262,144 tokens**. Confirm
the engine actually allocates/accepts your target context and survives a
long prompt:

```sh
# Watch GPU memory while sending a long-context request (Linux/NVIDIA)
nvidia-smi --query-gpu=memory.used,memory.total --format=csv -l 1
```

On a Mac, use Activity Monitor or `vm_stat` while loading a prompt of your
target size. Read engine startup logs for KV-cache allocation, confirm no layer
offload or context truncation, and verify the server's configuration rather
than relying on its advertised model name. If the model needs different
chat-template or reasoning-effort settings than the leaderboard row, record
that difference.

### Check OpenCode routing is local

```sh
# List configured providers and local model IDs
opencode models

# Probe through OpenCode using the configured provider ID for the local server
opencode run --archived --model <provider>/<model-id> "Reply with exactly: OK"
```

Confirm the configured provider points at `127.0.0.1`/LAN and does not fall back
to a hosted API. If you use an agent config, read it back and verify
`model.providerID`, `model.id`, and mode for each role.

## Interpret probe results

| Output | Meaning | Next step |
| --- | --- | --- |
| `MODELS reachable`, `CHAT reachable`, `TOOLS reachable` | Server, chat, and tool calls work | Measure long context, time, and memory; record |
| `MODELS unreachable` | Wrong URL/port, server down, TLS/auth issue | Start the engine, fix `LOCAL_BASE_URL` or `LOCAL_API_KEY` |
| `MODELS failed` | Non-JSON or no models from `/models` | Check endpoint path, engine logs, and loaded model |
| `CHAT timeout` | Model is slow, overloaded, or offloaded | Check GPU layers/offload, concurrency, context; retry once |
| `CHAT failed` with HTTP 4xx/5xx | Wrong model ID, context/config mismatch, or server error | Read response body and engine logs; fix model/template/context |
| `CHAT failed: no OK in reply` | Prompt/template issue or reasoning used all tokens | Raise `PROBE_MAX_TOKENS`; check chat template and stop tokens |
| `TOOLS failed: no get_time tool call` | Tool parser/template unsupported or model ignored tools | Enable the model's tool template (for example `--jinja`), update engine, or switch quant |
| `TOOLS failed` with HTTP 4xx | Server/tool-schema incompatibility | Check engine version and OpenAI tool-call support |

A model can load and chat while failing tool calling; do not assign it to an
agent role until the tool probe passes or you have tested the agent's exact
tools.

## Record template

| Field | Example |
| --- | --- |
| Probe date | 2026-12-23 |
| Leaderboard snapshot | 2026-12-23 03:54 UTC (`index.json` updated) |
| Leaderboard row | `Muse-Glimmer-1.5-30B Q8_0 (llama.cpp, default)` (#4) |
| Status / harness | official; Pi 1.10.0 |
| Index (95% CI) | 77.1 (71.0–82.6) |
| DeepSWE / TB 2.1 | DeepSWE 73.5; TB 2.1 80.7 |
| Repo / quant / revision | `unsloth/Muse-Glimmer-1.5-30B-GGUF`, `Q8_0`, commit `<sha>` |
| Engine / build | llama.cpp `<build/version>` |
| Hardware | `<GPU or Mac chip>`, `<VRAM or RAM>`, driver `<version>` |
| Context / output / slots | 262,144 tokens; max output `<n>`; 1 slot |
| Reasoning / sampling / template | default effort; model-card sampling; template `<name>` |
| Published memory | 33.3 GB VRAM / 34.7 GB unified |
| Measured peak memory | `<n>` GB VRAM / `<n>` GB system RAM |
| Probe results | models ✓, chat ✓, tools ✓, long-context ✓ |
| Speed | `<n>` tok/s; `<n>` min for a representative task |
| Local endpoint / provider | `http://127.0.0.1:8080/v1`; OpenCode provider `<id>` |
| Privacy/license check | local-only, telemetry off, license `<name>` reviewed |
| Role / fallback | implementer; fallback `Muse-Glimmer-1.5-30B UD-Q4_K_XL` |
| Notes | any failed quant/template, leaderboard caveat, or measured limit |

Keep the record beside the agent or project configuration so a later failure
has context.

## Re-verification triggers

- before any long or expensive run;
- when `index.json` or `tb41.json` changes (`updated` timestamp moves);
- after a new quant, fine-tune, repo revision, engine build, or chat template;
- after an OOM, timeout, tool-call failure, or unexpected quality drop;
- when hardware, driver, context length, concurrency, or GPU layout changes;
- when a provisional row moves or a model disappears from the leaderboard.
