"""Offline decision helper. Emits JSON; never invokes engines or executes input."""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ENGINES = {"phaser", "three", "godot", "unity", "unreal"}
AXES = {"loop", "controls", "slice", "feasibility", "qa", "performance", "accessibility", "rights"}
ABOUT = {
    "phaser": ("Framework for browser 2D and input/collision loops", "three"),
    "three": ("Browser 3D rendering with control over scene and frame loop", "godot"),
    "godot": ("Integrated open-source native 2D/3D editor and export workflow", "unity"),
    "unity": ("Existing Unity pipeline, C# team or Unity-specific requirements", "godot"),
    "unreal": ("Existing Unreal pipeline or evidenced high-fidelity native 3D need", "unity"),
}
SPECIALISTS = {
    "phaser": ["phaser4-core"], "three": ["threejs-game-director"],
    "godot": ["engine-guide", "godot-ai"], "unity": ["unity-mcp"], "unreal": ["unreal-mcp"],
}

def strings(b, key):
    values = b.get(key, [])
    if not isinstance(values, list) or not all(isinstance(i, str) for i in values):
        raise ValueError(f"{key} must be an array of strings")
    return set(values)

def route(b):
    if not isinstance(b, dict):
        raise ValueError("brief must be a JSON object")
    intent, target, dim = b.get("intent", "plan"), b.get("target"), b.get("dimension")
    existing, required = b.get("existing_engine"), b.get("required_engine")
    if intent not in ("build", "review", "plan") or target not in ("web", "desktop", "mobile", "console") or dim not in ("2d", "3d"):
        raise ValueError("invalid intent, target or dimension")
    for x in (existing, required):
        if x is not None and (not isinstance(x, str) or x not in ENGINES):
            raise ValueError("unsupported declared engine; stop automatic dispatch, preserve project")
    available, features = strings(b, "available"), strings(b, "features")
    preference = b.get("preference")
    if existing and required and existing != required:
        return {"intent": intent, "state": "blocked", "engine": existing, "reason": "Conflicting engine requirements: no silent migration."}
    if existing or required:
        engine = existing or required
        basis = "Preserve the detected project engine." if existing else "User requires this engine."
    elif target == "web":
        engine = "phaser" if dim == "2d" else "three"
        basis = "Web-first default; verify device renderer, input and bundle."
    else:
        engine = "unity" if preference == "csharp" else "unreal" if preference == "high_fidelity" and dim == "3d" and target == "desktop" else "godot"
        basis = "Native default or explicit team preference; verify export feasibility."
    why, alt = ABOUT[engine]
    chosen = next((s for s in SPECIALISTS[engine] if s in available), None)
    support = []
    if target == "web":
        support.append("playwright")
    if engine == "three" and "physics" in features:
        support.append("rapier")
    if "pixel-vfx" in features and dim == "2d":
        support.append("pixelfx")
    if features & {"spine-animation", "spine-rig", "2d-art-qa", "vfx-png"}:
        support.append("t3-game-art-lab")
    if dim == "3d" and features & {"characters", "mesh-generation"}:
        support.append(next((s for s in ("blender-director", "mcp-for-blender") if s in available), "blender-director"))
    for feature, specialist in [("mesh-generation","trellis"),("music","ace-step"),("wechat","dsh")]:
        if feature in features and (feature != "mesh-generation" or dim == "3d") and (feature != "wechat" or target == "web"):
            support.append(specialist)
    blockers = []
    if target == "console" and "console-export-verified" not in available:
        blockers.append("Console export authorization and compatible platform tooling not verified.")
    if engine in {"phaser", "three"} and target in {"mobile","desktop"} and "native-wrapper-verified" not in available:
        blockers.append("Browser library requires a verified wrapper for the requested native target.")
    if target == "web" and engine in {"godot", "unity", "unreal"} and "web-export-verified" not in available:
        blockers.append("Verified version-specific web export path required for the chosen native editor.")
    if engine not in available:
        blockers.append("Compatible engine/toolchain not verified: "+engine)
    return {
        "intent": intent, "engine": engine, "reason": basis+" "+why,
        "alternative": {"engine": alt, "why_not": "Does not preserve the specified engine." if (existing or required) else "Lower fit for the selected target/team preference; reassess only if a spike falsifies this choice."},
        "state": "blocked" if blockers else ("ready-for-judge" if intent == "build" else "plan-only"),
        "blockers": blockers, "specialist": chosen, "fallback": None if chosen else "Use verified engine-native docs and tooling if available; never auto-install.",
        "support": [{"name": n, "available": n in available} for n in support],
        "authorized_mods": "Only first-party SDK or owned asset workflow after authorization." if "authorized-mods" in features else None,
        "executes": False,
    }

def brief_digest(brief):
    wire = json.dumps(brief, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(wire.encode("ascii")).hexdigest()

def gate(brief, plan, receipt):
    r = route(brief)
    reasons = []
    if r["intent"] != "build":
        reasons.append("Explicit build intent required.")
    if r["state"] != "ready-for-judge":
        reasons.extend(r.get("blockers") or [r["reason"]])
    if not plan.strip():
        reasons.append("Plan is empty.")
    if not isinstance(receipt, dict):
        return {"allowed": False, "reasons": reasons+["Judge receipt must be a JSON object."], "route": r}
    if receipt.get("verdict") != "GO":
        reasons.append("Judge verdict is not GO.")
    if receipt.get("brief_sha256") != brief_digest(brief):
        reasons.append("Receipt does not match the route brief; re-judge.")
    if receipt.get("plan_sha256") != hashlib.sha256(plan).hexdigest():
        reasons.append("Receipt does not match the exact plan bytes; re-judge.")
    axes = receipt.get("axes")
    if not isinstance(axes, dict) or set(axes) != AXES or any(
        not isinstance(a, dict) or a.get("assessment") != "pass"
        or not isinstance(a.get("evidence"), str) or not a["evidence"].strip()
        for a in (axes or {}).values()
    ):
        reasons.append("All eight axes require passing assessments and evidence.")
    f = receipt.get("findings")
    if not isinstance(f, list) or any(
        not isinstance(x, dict) or x.get("priority") not in ("critical","high","medium","low")
        or not isinstance(x.get("resolved"), bool)
        or (x["priority"] in ("critical", "high") and not x["resolved"])
        for x in f
    ):
        reasons.append("Malformed finding or unresolved critical/high risk.")
    a = receipt.get("acceptance")
    if not isinstance(a, list) or not a or any(not isinstance(s,str) or not s.strip() for s in a):
        reasons.append("Concrete acceptance tests required.")
    return {"allowed": not reasons, "reasons": reasons, "route": r}

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("route").add_argument("brief", type=Path)
    sub.add_parser("fingerprint").add_argument("brief", type=Path)
    check = sub.add_parser("gate")
    for n in ("brief", "plan", "receipt"):
        check.add_argument(n, type=Path)
    a = parser.parse_args()
    try:
        b = json.loads(a.brief.read_text(encoding="utf-8"))
        if a.cmd == "route":
            result = route(b)
        elif a.cmd == "fingerprint":
            route(b)
            result = {"brief_sha256": brief_digest(b)}
        else:
            result = gate(b, a.plan.read_bytes(), json.loads(a.receipt.read_text(encoding="utf-8")))
    except (ValueError, TypeError, OSError) as e:
        print(json.dumps({"error": str(e)}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 1 if a.cmd == "gate" and not result["allowed"] else 0

if __name__ == "__main__":
    sys.exit(main())
