#!/usr/bin/env python3
"""Validate declared StoryTime identity and evidence. No network, generation or spend.
This does not recognize characters. PASS requires truthful external visual/audio review.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CANON = {"juka": ("assistant", "cloud-2d"), "oruga": ("user", "caterpillar-guayabera")}
PREFLIGHT = ("visual_reference_match", "casting_matches_characters", "branding_matches_reference", "instructions_and_permissions_checked")
DELIVERY = ("identity_all_scenes", "speaker_visual_match", "original_branding", "bong_owner_and_events", "voice_content", "audio_mix", "captions", "facts_and_scope")


def sha(path):
    with path.open("rb") as f:
        h = hashlib.file_digest(f, "sha256")
    return h.hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def need(value, message, errors):
    if not value:
        errors.append(message)


def resolve_asset(base, item, label, errors):
    value = item.get("path", "") if isinstance(item, dict) else ""
    if not value:
        errors.append(f"{label}: missing path")
        return None
    path = (base / value).resolve()
    if not path.is_file():
        errors.append(f"{label}: file missing: {path}")
        return None
    need(sha(path) == item.get("sha256"), f"{label}: SHA-256 mismatch", errors)
    return path


def init_contract(output):
    manifest = read(ROOT / "assets/manifest.json")
    chars = {}
    for who, (role, avatar) in CANON.items():
        options = [f for f in manifest["files"] if f.get("role") == who and Path(f["path"]).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")]
        if not options:
            raise ValueError(f"No canonical image recorded for {who}")
        ref = options[0]
        chars[who] = {"role": role, "avatar": avatar, "reference": {"path": ref["path"], "sha256": ref["sha256"]}, "visually_reviewed": False}
    data = {"schema_version": 1, "skill_sha256": sha(ROOT / "SKILL.md"), "read_complete": False,
            "characters": chars, "assets": [], "video_spec": {"width": 1080, "height": 1920, "duration_min": 1, "duration_max": 300, "audio_required": True},
            "branding": {"hashtag": "#StoryTime", "logo_asset_id": "", "intro": "Hashtag StoryTime, con Profe Oruga.", "outro": "Esto fue StoryTime, con Profe Oruga."},
            "scenes": [], "preflight_checks": {k: "UNKNOWN" for k in PREFLIGHT},
            "notes": "Complete from the real request and visual review. Never turn UNKNOWN into PASS without evidence."}
    if output.exists():
        raise ValueError(f"Refusing to overwrite existing contract: {output}")
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created incomplete contract: {output}")


def preflight(contract_path):
    d = read(contract_path)
    errors = []
    need(d.get("schema_version") == 1, "schema_version must be 1", errors)
    need(d.get("skill_sha256") == sha(ROOT / "SKILL.md"), "Read the current complete SKILL.md; its hash differs", errors)
    need(d.get("read_complete") is True, "Complete skill reading not recorded", errors)
    manifest = read(ROOT / "assets/manifest.json")
    manifest_files = {x["path"]: x for x in manifest["files"]}
    chars = d.get("characters", {})
    need(set(chars) == set(CANON), "Character IDs must be exactly juka and oruga", errors)
    for who, (role, avatar) in CANON.items():
        c = chars.get(who, {})
        need(c.get("role") == role and c.get("avatar") == avatar, f"Identity swap or unknown identity for {who}: expected {role}/{avatar}", errors)
        need(c.get("visually_reviewed") is True, f"{who}: visual reference review is UNKNOWN", errors)
        ref = c.get("reference", {})
        recorded = manifest_files.get(ref.get("path"), {})
        need(recorded.get("role") == who and recorded.get("sha256") == ref.get("sha256"), f"{who}: reference not in canonical manifest under correct identity", errors)
        resolve_asset(ROOT / "assets", ref, who + " reference", errors)
    asset_list = d.get("assets", [])
    ids = [a.get("id") for a in asset_list]
    need(len(ids) == len(set(ids)) and all(ids), "Asset IDs must be unique and nonempty", errors)
    assets = {a.get("id"): a for a in asset_list}
    for a in asset_list:
        need(a.get("owner") in ("juka", "oruga", "brand", "other"), f"Unknown asset owner: {a.get('id')}", errors)
        resolve_asset(contract_path.parent, a, "asset " + str(a.get("id")), errors)
    branding = d.get("branding", {})
    need(branding.get("hashtag") == "#StoryTime", "Hashtag must be #StoryTime", errors)
    need(assets.get(branding.get("logo_asset_id"), {}).get("owner") in ("oruga", "brand"), "Missing Oruga-owned brand/logo asset", errors)
    for key, text in (("intro", "Hashtag StoryTime, con Profe Oruga."), ("outro", "Esto fue StoryTime, con Profe Oruga.")):
        if branding.get(key) != text:
            variations = d.get("user_requested_variations", {})
            need(bool(variations.get(key, {}).get("exact_user_request")), f"{key}: different or absent without recorded explicit request", errors)
    spec = d.get("video_spec", {})
    need(all(isinstance(spec.get(k), (int, float)) and spec[k] > 0 for k in ("width", "height", "duration_min", "duration_max")), "Missing positive video dimensions/duration bounds", errors)
    need(isinstance(spec.get("audio_required"), bool), "Declare whether audio is required", errors)
    if all(isinstance(spec.get(k), (int, float)) for k in ("duration_min", "duration_max")):
        need(spec["duration_min"] <= spec["duration_max"], "Invalid duration bounds", errors)
    scenes = d.get("scenes", [])
    need(bool(scenes), "No scene contract", errors)
    scene_ids = [s.get("id") for s in scenes]
    need(len(scene_ids) == len(set(scene_ids)) and all(scene_ids), "Scene IDs must be unique and nonempty", errors)
    for s in scenes:
        label = str(s.get("id"))
        visible = s.get("visible", [])
        need(isinstance(visible, list) and set(visible) <= set(CANON), f"{label}: unknown visible character", errors)
        need(s.get("speaker") in ("juka", "oruga", "narrator", "none"), f"{label}: unknown speaker", errors)
        text = s.get("line", "").lower()
        if s.get("juka_self_intro") or "soy juka" in text or "soy yuka" in text:
            need(s.get("speaker") == "juka" and "juka" in visible, f"{label}: Juka introduction must show and be spoken by Juka", errors)
        for ev in s.get("events", []):
            if ev.get("type") in ("bong", "inhale", "exhale", "cough"):
                need(ev.get("owner") == "oruga" and "oruga" in visible, f"{label}: bong/cough event must belong to visible Oruga", errors)
                need(isinstance(ev.get("start"), (float, int)) and isinstance(ev.get("end"), (float, int)) and 0 <= ev["start"] < ev["end"], f"{label}: event needs a valid interval", errors)
    for k in PREFLIGHT:
        need(d.get("preflight_checks", {}).get(k) == "PASS", f"Preflight {k} is FAIL or UNKNOWN", errors)
    return d, errors


def delivery(contract_path, report_path, d, errors):
    r = read(report_path)
    need(r.get("contract_sha256") == sha(contract_path), "Review is not for this frozen contract", errors)
    path = resolve_asset(report_path.parent, r.get("final_video", {}), "final export", errors)
    for k in DELIVERY:
        need(r.get("checks", {}).get(k) == "PASS", f"Delivery {k} is FAIL or UNKNOWN", errors)
    seen = set()
    for e in r.get("evidence", []):
        need(isinstance(e.get("time_seconds"), (float, int)) and e["time_seconds"] >= 0, "Evidence needs a timestamp", errors)
        need(e.get("status") == "PASS" and bool(e.get("observation")), "Evidence missing actual observation/PASS", errors)
        resolve_asset(report_path.parent, e.get("frame", {}), "decoded evidence frame", errors)
        seen.add(e.get("scene_id"))
    for s in d.get("scenes", []):
        need(s["id"] in seen, f"No decoded visual evidence for scene {s['id']}", errors)
        if s.get("events"):
            need(any(x.get("scene_id") == s["id"] and x.get("status") == "PASS" and x.get("method") and x.get("observed_interval") for x in r.get("interval_reviews", [])), f"No continuous/temporal event review for {s['id']}", errors)
    if path:
        need(shutil.which("ffprobe") is not None and shutil.which("ffmpeg") is not None, "ffmpeg/ffprobe required for complete decode", errors)
        if shutil.which("ffprobe") and shutil.which("ffmpeg"):
            p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", str(path)], capture_output=True, text=True)
            need(p.returncode == 0, "ffprobe failed", errors)
            if p.returncode == 0:
                meta = json.loads(p.stdout)
                need(any(s.get("codec_type") == "video" for s in meta.get("streams", [])), "No video stream", errors)
                duration = float(meta.get("format", {}).get("duration", 0))
                need(duration > 0, "Empty video duration", errors)
                spec = d.get("video_spec", {})
                video = next((s for s in meta.get("streams", []) if s.get("codec_type") == "video"), {})
                need(video.get("width") == spec.get("width") and video.get("height") == spec.get("height"), "Export dimensions differ from contract", errors)
                need(spec.get("duration_min", 0) <= duration <= spec.get("duration_max", 0), "Export duration outside contract", errors)
                if spec.get("audio_required"):
                    need(any(s.get("codec_type") == "audio" for s in meta.get("streams", [])), "Required audio stream is absent", errors)
            p = subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-f", "null", "-"], capture_output=True, text=True)
            need(p.returncode == 0 and not p.stderr.strip(), "Complete audio/video decode failed: " + p.stderr[:300], errors)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode", choices=("init", "preflight", "delivery"))
    p.add_argument("contract", type=Path)
    p.add_argument("--review", type=Path)
    a = p.parse_args()
    try:
        if a.mode == "init":
            init_contract(a.contract)
            return 0
        d, errors = preflight(a.contract.resolve())
        if a.mode == "delivery":
            if a.review is None:
                errors.append("--review is required")
            else:
                delivery(a.contract.resolve(), a.review.resolve(), d, errors)
        print(json.dumps({"result": "FAIL" if errors else "PASS", "mode": a.mode,
                          "scope": "File integrity, declared identity/casting and recorded evidence; not automatic semantic or visual recognition", "errors": errors}, ensure_ascii=False, indent=2))
        return 1 if errors else 0
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(json.dumps({"result": "FAIL", "errors": [str(e)]}, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    sys.exit(main())
