#!/usr/bin/env python3
"""Rent ONE RunPod pod for this episode's render (SKILL.md step 7).

usage: python pod_rent.py <name> <pubkey_path>
Prints one JSON line: {"name", "gpu", "id", "costPerHr"}.

Same podFindAndDeployOnDemand GraphQL mutation pattern as
~/.claude/skills/train-anime-model/scripts/deploy.py (imported read-only, never edited;
this wrapper adds supportPublicIp), but sized
for a Remotion/Chrome headless render instead of a training job: 60 GB container disk, at
least 16 vCPU / 32 GB RAM, and a GPU order that favors availability over raw training power.

Refuses to run unless RUNPOD_KEY_FILE points at an existing file with your
PERSONAL key and RUNPOD_API_KEY is unset, so this can never rent on a work account by
accident.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

RUNPOD_SCRIPTS_DIR = Path.home() / ".claude" / "skills" / "train-anime-model" / "scripts"

sys.dont_write_bytecode = True
if str(RUNPOD_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(RUNPOD_SCRIPTS_DIR))

GPUS = [
    "NVIDIA GeForce RTX 4090",
    "NVIDIA RTX A5000",
    "NVIDIA A40",
    "NVIDIA RTX A6000",
    "NVIDIA L40S",
]
IMAGE = "runpod/pytorch:2.4.0-py3.11-cuda12.4.1-devel-ubuntu22.04"
CONTAINER_DISK_GB = 60
MIN_VCPU = 16
MIN_MEMORY_GB = 32


def check_personal_key() -> None:
    if os.environ.get("RUNPOD_API_KEY", "").strip():
        sys.exit(
            "pod_rent.py REFUSED: RUNPOD_API_KEY is set; this script only runs against the "
            "personal RUNPOD_KEY_FILE (run with `env -u RUNPOD_API_KEY`)"
        )
    key_file = os.environ.get("RUNPOD_KEY_FILE", "")
    if not key_file or not Path(key_file).expanduser().is_file():
        sys.exit(
            f"pod_rent.py REFUSED: RUNPOD_KEY_FILE={key_file!r} is not a file; "
            "point it at the file that holds your personal key"
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="pod name")
    parser.add_argument("pubkey_path", help="path to an SSH public key file")
    args = parser.parse_args()

    check_personal_key()

    from runpod_common import gql  # noqa: E402  (sys.path must be set up first)

    public_key = Path(args.pubkey_path).read_text(encoding="utf-8").strip()

    for gpu in GPUS:
        query = (
            "mutation { podFindAndDeployOnDemand(input: { cloudType: ALL, supportPublicIp: true, "
            "gpuCount: 1, volumeInGb: 0, containerDiskInGb: %d, minVcpuCount: %d, "
            "minMemoryInGb: %d, gpuTypeId: \"%s\", name: \"%s\", imageName: \"%s\", "
            "ports: \"22/tcp\", env: [{ key: \"PUBLIC_KEY\", value: \"%s\" }] }) "
            "{ id costPerHr } }"
        ) % (CONTAINER_DISK_GB, MIN_VCPU, MIN_MEMORY_GB, gpu, args.name, IMAGE, public_key)

        data = gql(query)
        pod = (data.get("data") or {}).get("podFindAndDeployOnDemand")
        if pod:
            print(json.dumps({"name": args.name, "gpu": gpu, **pod}))
            return 0
        print(f"no capacity: {gpu}", file=sys.stderr)

    sys.exit("pod_rent.py FAILED: no capacity on any GPU in the order")


if __name__ == "__main__":
    sys.exit(main())
