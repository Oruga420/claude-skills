#!/usr/bin/env python3
"""Spend and model gate for this episode (ACs SPEND and MODELS).

Default mode checks the logged Higgsfield credit total and the charge-probe
lines in logs/generations.jsonl. --models checks the set of models used.
--add appends one logged call as a JSON line (adding a timestamp).
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import ROOT, episode  # noqa: E402

PROBE_OVERAGE_RATIO = 1.2
SPEND_CAP = int(episode().get("spend_cap_credits", 850))
ALLOWED_MODELS = set(episode().get("allowed_models", ["seedance_2_5"]))


def read_log_lines(path: Path) -> list[dict[str, Any]]:
    """Read and parse every non-blank line of a jsonl log. Empty/missing -> []."""
    if not path.exists():
        return []
    entries: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        entries.append(json.loads(line))
    return entries


def cmd_spend(path: Path) -> int:
    entries = read_log_lines(path)
    if not entries:
        print("SPEND_BAD empty log")
        return 1

    logged = sum(
        e.get("credits", 0) for e in entries
        if e.get("status") in ("submitted", "completed")
    )

    probes = [e for e in entries if e.get("type") == "probe"]
    clean_probes = [p for p in probes if p.get("result") == "clean"]

    if logged > SPEND_CAP:
        print(f"SPEND_BAD logged={logged} over cap {SPEND_CAP}")
        return 1

    for probe in clean_probes:
        delta = probe.get("balance_before", 0) - probe.get("balance_after", 0)
        quote = probe.get("quote", 0)
        if delta > PROBE_OVERAGE_RATIO * quote:
            print(f"SPEND_BAD clean probe over {PROBE_OVERAGE_RATIO}x quote (job_id={probe.get('job_id', '?')})")
            return 1

    if any(p.get("result") == "inconclusive" for p in probes):
        probe_status = "inconclusive"
    elif clean_probes:
        probe_status = "clean"
    else:
        probe_status = "none"

    print(f"SPEND_OK logged={logged} probe={probe_status}")
    return 0


def cmd_models(path: Path) -> int:
    entries = read_log_lines(path)
    if not entries:
        print("MODELS_BAD empty log")
        return 1

    models = {e["model"] for e in entries if e.get("type") != "probe" and "model" in e}
    listing = ",".join(sorted(models))

    if models and models <= ALLOWED_MODELS:
        print(f"MODELS_OK {listing}")
        return 0

    print(f"MODELS_BAD {listing}")
    return 1


def cmd_add(path: Path, payload_json: str) -> int:
    try:
        entry = json.loads(payload_json)
    except json.JSONDecodeError as exc:
        print(f"ADD_BAD invalid json: {exc}", file=sys.stderr)
        return 1
    if not isinstance(entry, dict):
        print("ADD_BAD payload must be a JSON object", file=sys.stderr)
        return 1

    entry.setdefault("ts", datetime.now(timezone.utc).isoformat())
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"ADD_OK {path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Spend and model gate for this episode.")
    parser.add_argument("--models", action="store_true", help="check the set of models used instead of spend")
    parser.add_argument("--add", metavar="JSON", default=None, help="append one JSON object as a log line")
    parser.add_argument("--log", default=None, help="override logs/generations.jsonl path (testing)")
    args = parser.parse_args()

    path = Path(args.log) if args.log else ROOT / "logs" / "generations.jsonl"

    if args.add is not None:
        return cmd_add(path, args.add)
    if args.models:
        return cmd_models(path)
    return cmd_spend(path)


if __name__ == "__main__":
    sys.exit(main())
