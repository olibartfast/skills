#!/usr/bin/env bash
# Probe a local OpenAI-compatible endpoint for liveness, chat, and tool calling.
#
# Usage:
#   ./probe-local-endpoint.sh [model-id]
#
# Environment:
#   LOCAL_BASE_URL   server base URL, including /v1 (default http://127.0.0.1:8080/v1)
#   LOCAL_API_KEY    optional bearer token for the local server
#   PROBE_TIMEOUT    per-request timeout in seconds (default 120)
#   PROBE_MAX_TOKENS max tokens for the chat probe (default 64)
#   PROBE_TOOL_CALLS set to 0 to skip the tool-call probe (default 1)
#
# If model-id is omitted, the first model returned by GET /models is used.
# Does not modify configuration.

set -uo pipefail

base_url="${LOCAL_BASE_URL:-http://127.0.0.1:8080/v1}"
base_url="${base_url%/}"
timeout_s="${PROBE_TIMEOUT:-120}"
max_tokens="${PROBE_MAX_TOKENS:-64}"
probe_tools="${PROBE_TOOL_CALLS:-1}"
requested_model="${1:-}"

if ! command -v curl >/dev/null 2>&1; then
  echo "curl not found in PATH" >&2
  exit 127
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found in PATH (needed to parse JSON responses)" >&2
  exit 127
fi

tmpdir="$(mktemp -d)"
trap 'rm -rf "$tmpdir"' EXIT

curl_args=(-sS --connect-timeout 5 --max-time "$timeout_s")
if [ -n "${LOCAL_API_KEY:-}" ]; then
  curl_args+=(-H "Authorization: Bearer ${LOCAL_API_KEY}")
fi

printf '%-10s %-12s %s\n' "CHECK" "STATUS" "DETAIL"

# ---------------------------------------------------------------------------
# 1. Model list / reachability
# ---------------------------------------------------------------------------
models_body="$tmpdir/models.json"
models_rc=0
curl "${curl_args[@]}" -o "$models_body" \
  "${base_url}/models" 2>"$tmpdir/models.err" || models_rc=$?

if [ "$models_rc" -ne 0 ]; then
  detail="$(tr -s '[:space:]' ' ' <"$tmpdir/models.err" | cut -c1-160)"
  printf '%-10s %-12s %s\n' "MODELS" "unreachable" "${detail:-curl failed}"
  echo "Is the server running at ${base_url}?" >&2
  exit 2
fi

models_txt="$tmpdir/models.txt"
if ! python3 - "$models_body" >"$models_txt" <<'PY'
import json
import sys

try:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception as exc:
    print(f"invalid JSON: {exc}", file=sys.stderr)
    sys.exit(1)

rows = data.get("data") if isinstance(data, dict) else data
if not isinstance(rows, list):
    rows = []
for row in rows:
    if isinstance(row, str):
        print(row)
    elif isinstance(row, dict):
        model_id = row.get("id") or row.get("name") or row.get("model")
        if model_id:
            print(model_id)
PY
then
  printf '%-10s %-12s %s\n' "MODELS" "failed" "GET /models returned invalid JSON"
  exit 2
fi

model_ids=()
while IFS= read -r line; do
  [ -n "$line" ] && model_ids+=("$line")
done <"$models_txt"
if [ "${#model_ids[@]}" -eq 0 ]; then
  printf '%-10s %-12s %s\n' "MODELS" "failed" "no models returned by GET /models"
  exit 2
fi

model_id="$requested_model"
if [ -z "$model_id" ]; then
  model_id="${model_ids[0]}"
fi

models_preview="$(printf '%s, ' "${model_ids[@]:0:4}")"
models_preview="${models_preview%, }"
if [ "${#model_ids[@]}" -gt 4 ]; then
  models_preview="${models_preview}, ..."
fi
models_detail="${#model_ids[@]} model(s): ${models_preview}"
if [ -n "$requested_model" ] && ! printf '%s\n' "${model_ids[@]}" | grep -Fxq -e "$model_id"; then
  models_detail="${models_detail}; requested model not listed (probing anyway)"
fi
printf '%-10s %-12s %s; using %s\n' "MODELS" "reachable" "$models_detail" "$model_id"

# ---------------------------------------------------------------------------
# 2. Chat completion
# ---------------------------------------------------------------------------
chat_payload="$tmpdir/chat-request.json"
python3 - "$model_id" "$max_tokens" >"$chat_payload" <<'PY'
import json
import sys

print(json.dumps({
    "model": sys.argv[1],
    "messages": [{"role": "user", "content": "Reply with exactly: OK"}],
    "temperature": 0,
    "max_tokens": int(sys.argv[2]),
}))
PY

chat_body="$tmpdir/chat-response.json"
chat_rc=0
chat_meta=""
chat_meta="$(curl "${curl_args[@]}" -X POST -H 'Content-Type: application/json' \
  -d @"$chat_payload" -o "$chat_body" -w '%{http_code} %{time_total}' \
  "${base_url}/chat/completions" 2>"$tmpdir/chat.err")" || chat_rc=$?

chat_ok=0
if [ "$chat_rc" -eq 28 ]; then
  printf '%-10s %-12s %s\n' "CHAT" "timeout" "no response in ${timeout_s}s"
elif [ "$chat_rc" -ne 0 ]; then
  detail="$(tr -s '[:space:]' ' ' <"$tmpdir/chat.err" | cut -c1-160)"
  printf '%-10s %-12s %s\n' "CHAT" "failed" "${detail:-curl failed}"
else
  chat_code="${chat_meta%% *}"
  chat_time="${chat_meta#* }"
  chat_detail="$(python3 - "$chat_body" <<'PY'
import json
import sys

try:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("non-JSON response")
    sys.exit(1)

choices = data.get("choices") or [] if isinstance(data, dict) else []
if not choices:
    if isinstance(data, dict) and data.get("error"):
        error = data["error"]
        if isinstance(error, dict):
            error = error.get("message") or json.dumps(error)
        print(str(error).replace("\n", " ")[:160])
    else:
        print("missing choices")
    sys.exit(1)

message = choices[0].get("message") or {}
content = message.get("content")
if isinstance(content, list):
    parts = []
    for item in content:
        if isinstance(item, dict):
            parts.append(str(item.get("text") or item.get("content") or ""))
        else:
            parts.append(str(item))
    content = "".join(parts)
content = (content or "").strip()
if "OK" in content:
    print(f"reply: {content[:80]}")
    sys.exit(0)
reasoning = (message.get("reasoning_content") or message.get("reasoning") or "").strip()
snippet = content or reasoning or json.dumps(message)[:160]
print(f"no OK in reply: {snippet[:160]}")
sys.exit(1)
PY
)"
  chat_parse_rc=$?
  if [ "$chat_code" = "200" ] && [ "$chat_parse_rc" -eq 0 ]; then
    printf '%-10s %-12s %s (%.2fs)\n' "CHAT" "reachable" "$chat_detail" "$chat_time"
    chat_ok=1
  else
    printf '%-10s %-12s HTTP %s: %s\n' "CHAT" "failed" "$chat_code" "$chat_detail"
  fi
fi

# ---------------------------------------------------------------------------
# 3. Tool-call probe
# ---------------------------------------------------------------------------
tools_ok=0
if [ "$probe_tools" = "0" ]; then
  printf '%-10s %-12s %s\n' "TOOLS" "skipped" "PROBE_TOOL_CALLS=0"
  tools_ok=1
else
  tools_payload="$tmpdir/tools-request.json"
  python3 - "$model_id" >"$tools_payload" <<'PY'
import json
import sys

print(json.dumps({
    "model": sys.argv[1],
    "messages": [{
        "role": "user",
        "content": "Call the get_time tool for timezone UTC. Do not answer in text.",
    }],
    "tools": [{
        "type": "function",
        "function": {
            "name": "get_time",
            "description": "Return the current time for a timezone.",
            "parameters": {
                "type": "object",
                "properties": {"timezone": {"type": "string"}},
                "required": ["timezone"],
            },
        },
    }],
    "tool_choice": "auto",
    "temperature": 0,
    "max_tokens": 128,
}))
PY
  tools_body="$tmpdir/tools-response.json"
  tools_rc=0
  tools_meta=""
  tools_meta="$(curl "${curl_args[@]}" -X POST -H 'Content-Type: application/json' \
    -d @"$tools_payload" -o "$tools_body" -w '%{http_code} %{time_total}' \
    "${base_url}/chat/completions" 2>"$tmpdir/tools.err")" || tools_rc=$?

  if [ "$tools_rc" -eq 28 ]; then
    printf '%-10s %-12s %s\n' "TOOLS" "timeout" "no response in ${timeout_s}s"
  elif [ "$tools_rc" -ne 0 ]; then
    detail="$(tr -s '[:space:]' ' ' <"$tmpdir/tools.err" | cut -c1-160)"
    printf '%-10s %-12s %s\n' "TOOLS" "failed" "${detail:-curl failed}"
  else
    tools_code="${tools_meta%% *}"
    tools_time="${tools_meta#* }"
    tools_detail="$(python3 - "$tools_body" <<'PY'
import json
import sys

try:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    print("non-JSON response")
    sys.exit(1)

choices = data.get("choices") or [] if isinstance(data, dict) else []
if not choices:
    if isinstance(data, dict) and data.get("error"):
        error = data["error"]
        if isinstance(error, dict):
            error = error.get("message") or json.dumps(error)
        print(str(error).replace("\n", " ")[:160])
    else:
        print("missing choices")
    sys.exit(1)

message = choices[0].get("message") or {}
tool_calls = message.get("tool_calls") or []
for call in tool_calls:
    function = call.get("function") or {}
    if function.get("name") == "get_time":
        print(f"tool_calls: get_time({function.get('arguments', '')})")
        sys.exit(0)
legacy = message.get("function_call") or {}
if legacy.get("name") == "get_time":
    print(f"function_call: get_time({legacy.get('arguments', '')})")
    sys.exit(0)
content = (message.get("content") or "").strip()
reasoning = (message.get("reasoning_content") or message.get("reasoning") or "").strip()
snippet = content or reasoning or json.dumps(message)[:160]
print(f"no get_time tool call: {snippet[:160]}")
sys.exit(1)
PY
)"
    tools_parse_rc=$?
    if [ "$tools_code" = "200" ] && [ "$tools_parse_rc" -eq 0 ]; then
      printf '%-10s %-12s %s (%.2fs)\n' "TOOLS" "reachable" "$tools_detail" "$tools_time"
      tools_ok=1
    else
      printf '%-10s %-12s HTTP %s: %s\n' "TOOLS" "failed" "$tools_code" "$tools_detail"
    fi
  fi
fi

if [ "$chat_ok" -eq 1 ] && [ "$tools_ok" -eq 1 ]; then
  if [ "$probe_tools" = "0" ]; then
    echo "Result: reachable for chat (tool-call probe skipped)."
  else
    echo "Result: reachable for chat and tool calls."
  fi
  exit 0
fi
echo "Result: probe failed; fix chat/tool-call issues before assigning agent roles." >&2
exit 1
