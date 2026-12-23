#!/usr/bin/env python3
"""Select local LLM rows from the OpenEvals Local LLM Leaderboard.

Downloads (or reuses cached) index.json, tb21.json, and results.json from the
Space, joins each ranked row with its engine, quant, repo, memory, cost, and
time, then filters and sorts for a hardware budget and agent role.

Examples:
  ./select-local-models.py --memory 24 --memory-kind vram --role implementer
  ./select-local-models.py --memory 48 --memory-kind unified --role reviewer \
      --exclude-base-family Muse-Glimmer-1.5-30B
  ./select-local-models.py --data-dir /path/to/cache --offline --include-api
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SPACE_URL = "https://huggingface.co/spaces/OpenEvals/local-llm-leaderboard"
RAW_URL = SPACE_URL + "/resolve/main/"
FILES = ("index.json", "tb21.json", "results.json")
CACHE_TTL_SECONDS = 6 * 60 * 60

ENGINE_ALIASES = {
    "llama.cpp": "llama.cpp",
    "llama-cpp": "llama.cpp",
    "llamacpp": "llama.cpp",
    "tabbyapi": "TabbyAPI",
    "tabby": "TabbyAPI",
    "exl3": "TabbyAPI",
    "vllm": "vLLM",
    "omlx": "oMLX",
    "api": "API",
}


def parse_args() -> argparse.Namespace:
    default_dir = os.environ.get(
        "LOCAL_LLM_LEADERBOARD_DIR",
        os.path.join(os.path.expanduser("~"), ".cache", "local-llm-leaderboard"),
    )
    parser = argparse.ArgumentParser(
        description="Filter and rank OpenEvals Local LLM Leaderboard rows.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--data-dir",
        default=default_dir,
        help="directory for cached leaderboard JSON (default: %(default)s)",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="never download; require the JSON files in --data-dir",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="download fresh JSON even if the cache is less than 6 hours old",
    )
    parser.add_argument(
        "--memory",
        type=float,
        metavar="GB",
        help="maximum published minimum memory for one request at 262,144 tokens",
    )
    parser.add_argument(
        "--memory-kind",
        choices=("vram", "unified"),
        default="vram",
        help="which memory figure to compare with --memory (default: vram)",
    )
    parser.add_argument(
        "--engine",
        action="append",
        metavar="NAME",
        help="keep engine (llama.cpp, TabbyAPI, vLLM, oMLX, API); repeatable",
    )
    parser.add_argument(
        "--role",
        choices=(
            "architect",
            "planner",
            "orchestrator",
            "implementer",
            "reviewer",
            "explorer",
        ),
        help="default sort: implementer by DeepSWE, explorer by time, others by index",
    )
    parser.add_argument(
        "--sort",
        choices=("index", "deepswe", "tb21", "time", "cost", "vram", "unified", "rank"),
        help="override the sort column",
    )
    parser.add_argument("--min-index", type=float, metavar="N")
    parser.add_argument("--min-deepswe", type=float, metavar="N")
    parser.add_argument(
        "--family",
        action="append",
        metavar="TEXT",
        help="keep rows whose family contains TEXT (case-insensitive); repeatable",
    )
    parser.add_argument(
        "--exclude-family",
        action="append",
        metavar="TEXT",
        help="drop rows whose family contains TEXT (case-insensitive); repeatable",
    )
    parser.add_argument(
        "--base-family",
        action="append",
        metavar="TEXT",
        help="keep rows whose base_model contains TEXT (case-insensitive); repeatable",
    )
    parser.add_argument(
        "--exclude-base-family",
        action="append",
        metavar="TEXT",
        help="drop rows whose base_model contains TEXT; use for reviewer independence",
    )
    parser.add_argument(
        "--include-provisional",
        action="store_true",
        help="include provisional rows (excluded by default)",
    )
    parser.add_argument(
        "--include-api",
        action="store_true",
        help="include hosted API reference rows (excluded by default)",
    )
    parser.add_argument("--top", type=int, default=10, metavar="N")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    return parser.parse_args()


def normalize_engine(value: str) -> str:
    key = value.strip().lower()
    if key not in ENGINE_ALIASES:
        valid = ", ".join(sorted(set(ENGINE_ALIASES.values())))
        raise SystemExit(f"unknown engine {value!r}; valid engines: {valid}")
    return ENGINE_ALIASES[key]


def flatten(values: list[str] | None) -> list[str]:
    result: list[str] = []
    for value in values or []:
        result.extend(part.strip() for part in value.split(",") if part.strip())
    return result


def ensure_file(data_dir: Path, name: str, offline: bool, refresh: bool) -> Path:
    path = data_dir / name
    if offline:
        if not path.is_file():
            raise SystemExit(
                f"offline mode: missing {path}; run once online or point --data-dir at cached JSON"
            )
        return path

    fresh = (
        path.is_file()
        and not refresh
        and time.time() - path.stat().st_mtime < CACHE_TTL_SECONDS
    )
    if fresh:
        return path

    url = RAW_URL + name
    request = urllib.request.Request(url, headers={"User-Agent": "select-local-models/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            payload = response.read()
        data_dir.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + ".tmp")
        tmp.write_bytes(payload)
        os.replace(tmp, path)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        if path.is_file():
            print(
                f"warning: could not refresh {url} ({exc}); using cached {path}",
                file=sys.stderr,
            )
        else:
            raise SystemExit(
                f"failed to download {url}: {exc}\n"
                f"Run once with network access, or pass --data-dir with cached {name}."
            ) from exc
    return path


def load_json(path: Path) -> dict:
    try:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"could not read {path}: {exc}") from exc


def build_rows(index: dict, tb21: dict, results: dict) -> list[dict]:
    tb_by_model = {row["model"]: row for row in tb21.get("rows", [])}
    res_by_model = {row["model"]: row for row in results.get("rows", [])}
    rows: list[dict] = []

    for ranked in index.get("rows", []):
        model = ranked.get("model")
        tb = tb_by_model.get(model, {})
        # index.json's deepswe_model points at the exact DeepSWE run used for the
        # index (Pi vs terminus-2). Fall back to tb21.json only if that row is
        # absent, and keep cost/time blank when the harness does not match.
        exact = res_by_model.get(ranked.get("deepswe_model"))
        fallback = res_by_model.get(tb.get("deepswe_model"))
        result = exact or fallback or {}

        rows.append(
            {
                "rank": ranked.get("rank"),
                "model": model,
                "status": ranked.get("status"),
                "index": ranked.get("index"),
                "index_ci_low": ranked.get("index_ci_low"),
                "index_ci_high": ranked.get("index_ci_high"),
                "deepswe": ranked.get("deepswe"),
                "deepswe_ci_low": ranked.get("deepswe_ci_low"),
                "deepswe_ci_high": ranked.get("deepswe_ci_high"),
                "deepswe_harness": ranked.get("deepswe_harness"),
                "tb21": ranked.get("tb21"),
                "tb21_ci_low": ranked.get("tb21_ci_low"),
                "tb21_ci_high": ranked.get("tb21_ci_high"),
                "engine": tb.get("engine") or result.get("engine"),
                "quant": tb.get("quant") or result.get("quant"),
                "family": tb.get("family") or result.get("family"),
                "base_model": tb.get("base_model") or result.get("base_model"),
                "repo": tb.get("repo"),
                "reasoning_effort": tb.get("reasoning_effort")
                or result.get("reasoning_effort"),
                "precision": tb.get("precision") or result.get("precision"),
                "serving": tb.get("serving") or result.get("serving"),
                "min_vram_gb": result.get("min_vram_gb"),
                "min_unified_gb": result.get("min_unified_gb"),
                "file_gb": result.get("file_gb"),
                "cost_per_task": exact.get("cost_per_task") if exact else None,
                "agent_minutes": exact.get("agent_minutes") if exact else None,
                "output_tokens_per_task": exact.get("output_tokens_per_task")
                if exact
                else None,
                "results_model": result.get("model"),
                "results_harness": result.get("harness"),
                "metrics_note": None
                if exact
                else "cost/time not matched to the selected DeepSWE harness",
            }
        )
    return rows


def contains_any(value: object, needles: list[str]) -> bool:
    if not needles:
        return False
    text = str(value or "").casefold()
    return any(needle.casefold() in text for needle in needles)


def sort_rows(rows: list[dict], key: str) -> list[dict]:
    def num(row: dict, field: str) -> float | None:
        value = row.get(field)
        return None if value is None else float(value)

    def rank_key(row: dict) -> tuple:
        value = num(row, "rank")
        return (value is None, value if value is not None else float("inf"))

    if key == "index":
        return sorted(
            rows,
            key=lambda r: (
                num(r, "index") is None,
                -(num(r, "index") or 0),
                -(num(r, "deepswe") or 0),
                -(num(r, "tb21") or 0),
                rank_key(r),
            ),
        )
    if key == "deepswe":
        return sorted(
            rows,
            key=lambda r: (
                num(r, "deepswe") is None,
                -(num(r, "deepswe") or 0),
                -(num(r, "index") or 0),
                rank_key(r),
            ),
        )
    if key == "tb21":
        return sorted(
            rows,
            key=lambda r: (
                num(r, "tb21") is None,
                -(num(r, "tb21") or 0),
                -(num(r, "index") or 0),
                rank_key(r),
            ),
        )
    if key in ("time", "cost"):
        field = "agent_minutes" if key == "time" else "cost_per_task"
        return sorted(
            rows,
            key=lambda r: (
                num(r, field) is None,
                num(r, field) if num(r, field) is not None else float("inf"),
                num(r, "cost_per_task")
                if key == "time" and num(r, "cost_per_task") is not None
                else num(r, "agent_minutes")
                if key == "cost" and num(r, "agent_minutes") is not None
                else float("inf"),
                -(num(r, "index") or 0),
                rank_key(r),
            ),
        )
    if key in ("vram", "unified"):
        field = "min_vram_gb" if key == "vram" else "min_unified_gb"
        return sorted(
            rows,
            key=lambda r: (
                num(r, field) is None,
                num(r, field) if num(r, field) is not None else float("inf"),
                -(num(r, "index") or 0),
                rank_key(r),
            ),
        )
    return sorted(rows, key=rank_key)


def fmt(value: object, digits: int = 2) -> str:
    if value is None:
        return "-"
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        if digits == 0:
            return f"{value:.0f}"
        text = f"{value:.{digits}f}"
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text
    return str(value)


def print_table(rows: list[dict], filters: list[str], meta: dict, total: int, notes: list[str]) -> None:
    if not filters:
        filters = ["none"]
    print(f"Local LLM Leaderboard | updated {meta.get('updated', 'unknown')}")
    if meta.get("definition"):
        print(meta["definition"])
    print("Filters: " + "; ".join(filters))
    print("Memory is the published minimum for one request at 262,144-token context.")
    print()
    if not rows:
        print("No matching rows.")
    for row in rows:
        status = row.get("status", "?")
        ci = ""
        if row.get("index_ci_low") is not None and row.get("index_ci_high") is not None:
            ci = f" [{fmt(row['index_ci_low'])}-{fmt(row['index_ci_high'])}]"
        print(
            f"#{fmt(row['rank'], 0)} {status}  "
            f"index {fmt(row['index'])}{ci}  "
            f"DeepSWE {fmt(row['deepswe'])}  TB2.1 {fmt(row['tb21'])}  "
            f"VRAM {fmt(row['min_vram_gb'])}  UNIF {fmt(row['min_unified_gb'])}  "
            f"FILE {fmt(row['file_gb'])}"
        )
        harness = row.get("deepswe_harness")
        harness_text = f"  deepswe-harness {harness}" if harness else ""
        print(
            f"    {row['model']}\n"
            f"    {row.get('engine', '-')} {row.get('quant', '-')} | "
            f"${fmt(row.get('cost_per_task'), 3)}/task, "
            f"{fmt(row.get('agent_minutes'))} min/task{harness_text} | "
            f"{row.get('repo') or '-'}"
        )
        print(
            f"    family {row.get('family', '-')} | base {row.get('base_model', '-')} | "
            f"reasoning {row.get('reasoning_effort', '-')} | "
            f"results {row.get('results_model', '-')}"
        )
        if row.get("metrics_note"):
            print(f"    note: {row['metrics_note']}")
        print()
    print(f"Showing {len(rows)} of {total} ranked rows.")
    for note in notes:
        print("Note: " + note)


def main() -> int:
    args = parse_args()
    data_dir = Path(args.data_dir).expanduser()
    files = {
        name: load_json(ensure_file(data_dir, name, args.offline, args.refresh))
        for name in FILES
    }
    all_rows = build_rows(files["index.json"], files["tb21.json"], files["results.json"])
    meta = {
        item.get("label"): item.get("value") for item in files["index.json"].get("meta", [])
    }

    rows = list(all_rows)
    notes: list[str] = []
    filters: list[str] = []

    if not args.include_provisional:
        before = len(rows)
        rows = [row for row in rows if row.get("status") == "official"]
        hidden = before - len(rows)
        if hidden:
            notes.append(f"{hidden} provisional rows hidden (use --include-provisional).")

    engines = [normalize_engine(value) for value in flatten(args.engine)]
    include_api = args.include_api or "API" in engines
    if not include_api:
        before = len(rows)
        rows = [row for row in rows if row.get("engine") != "API"]
        hidden = before - len(rows)
        if hidden:
            notes.append(f"{hidden} hosted API reference rows hidden (use --include-api).")

    if engines:
        wanted = {engine.casefold() for engine in engines}
        rows = [row for row in rows if str(row.get("engine", "")).casefold() in wanted]
        filters.append("engine=" + ",".join(engines))

    if args.memory is not None:
        field = "min_vram_gb" if args.memory_kind == "vram" else "min_unified_gb"
        missing = sum(1 for row in rows if row.get(field) is None)
        rows = [
            row
            for row in rows
            if row.get(field) is not None and float(row[field]) <= args.memory
        ]
        filters.append(f"{args.memory_kind} <= {fmt(args.memory, 2)} GB")
        if missing:
            notes.append(
                f"{missing} rows have no published {field} (for example vLLM/API) "
                "and were excluded by --memory."
            )

    if args.min_index is not None:
        rows = [
            row
            for row in rows
            if row.get("index") is not None and float(row["index"]) >= args.min_index
        ]
        filters.append(f"index >= {fmt(args.min_index, 2)}")

    if args.min_deepswe is not None:
        rows = [
            row
            for row in rows
            if row.get("deepswe") is not None
            and float(row["deepswe"]) >= args.min_deepswe
        ]
        filters.append(f"deepswe >= {fmt(args.min_deepswe, 2)}")

    families = flatten(args.family)
    if families:
        rows = [row for row in rows if contains_any(row.get("family"), families)]
        filters.append("family contains " + "/".join(families))

    exclude_families = flatten(args.exclude_family)
    if exclude_families:
        rows = [row for row in rows if not contains_any(row.get("family"), exclude_families)]
        filters.append("family excludes " + "/".join(exclude_families))

    base_families = flatten(args.base_family)
    if base_families:
        rows = [row for row in rows if contains_any(row.get("base_model"), base_families)]
        filters.append("base_model contains " + "/".join(base_families))

    exclude_base_families = flatten(args.exclude_base_family)
    if exclude_base_families:
        rows = [
            row
            for row in rows
            if not contains_any(row.get("base_model"), exclude_base_families)
        ]
        filters.append("base_model excludes " + "/".join(exclude_base_families))

    role_sort = {"implementer": "deepswe", "explorer": "time"}
    sort_key = args.sort or role_sort.get(args.role, "index")
    if args.role:
        filters.append(f"role={args.role}")
    filters.append(f"sort={sort_key}")

    rows = sort_rows(rows, sort_key)
    if args.top >= 0:
        shown = rows[: args.top]
    else:
        shown = rows

    if args.json:
        payload = {
            "leaderboard": {
                "space": SPACE_URL,
                "updated": meta.get("updated"),
                "definition": meta.get("definition"),
            },
            "filters": {
                "memory": args.memory,
                "memory_kind": args.memory_kind,
                "engines": engines,
                "role": args.role,
                "sort": sort_key,
                "include_provisional": args.include_provisional,
                "include_api": args.include_api,
            },
            "total_ranked_rows": len(all_rows),
            "matched_rows": len(rows),
            "rows": shown,
            "notes": notes,
        }
        json.dump(payload, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    print_table(shown, filters, meta, len(all_rows), notes)
    return 0


if __name__ == "__main__":
    sys.exit(main())
