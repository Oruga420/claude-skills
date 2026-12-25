#!/usr/bin/env python3
"""Voice every scene of script/narration.json with ElevenLabs and verify each take with STT.

Costs ElevenLabs characters (Oruga's personal account, key resolved by ruche's eleven.py:
env, then ~/.claude/talk2me/.env; only the variable name is ever printed). Run with
`python -B` so no __pycache__ lands in the shared ruche folder.

Why STT: the Luna maria clone inserts "eh", stutters and invented words at random (ep 01:
s2 took 9 tries). Every take is transcribed with scribe_v1 and compared word by word to the
script; a take with an extra filler, a stutter or a missing word is redone, up to MAX_TRIES.
No clean take keeps the closest one and marks the scene `unclean` (never pretends it matched).

Word timings come from the /with-timestamps endpoint (eleven.tts_timed, which also sends the
stable VOICE_SETTINGS: the voice's saved settings add noises between words). There is NO
fallback to estimated timings.

Writes audio/voice/<id>.mp3, script/words.json and script/timing.json.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _ep import ROOT, RUCHE_SCRIPTS, ffprobe_duration, load_json  # noqa: E402

sys.path.insert(0, str(RUCHE_SCRIPTS))
import eleven  # noqa: E402

import requests  # noqa: E402

MAX_TRIES = 8
STT_URL = "https://api.elevenlabs.io/v1/speech-to-text"
FILLERS = {"eh", "em", "mmm", "mm", "este", "ehh", "ah", "um", "uh"}
NUMBER_WORDS_OK = 0.93  # ratio that still counts as a match when no filler was added


UNITS = ("cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince "
         "dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro "
         "veinticinco veintiseis veintisiete veintiocho veintinueve").split()
TENS = {3: "treinta", 4: "cuarenta", 5: "cincuenta", 6: "sesenta", 7: "setenta", 8: "ochenta", 9: "noventa"}
HUNDREDS = {1: "ciento", 2: "doscientos", 3: "trescientos", 4: "cuatrocientos", 5: "quinientos",
            6: "seiscientos", 7: "setecientos", 8: "ochocientos", 9: "novecientos"}
# Gender and apocope variants fold to one form on BOTH sides of the comparison.
FOLD = {"un": "uno", "una": "uno", "veintiun": "veintiuno", "veintiuna": "veintiuno"}


def es_words(n: int) -> str:
    """Spanish words for 0 <= n < 1,000,000, accents stripped (scribe writes digits, the script words)."""
    if n < 30:
        return UNITS[n]
    if n < 100:
        tens, unit = divmod(n, 10)
        return TENS[tens] + (" y " + UNITS[unit] if unit else "")
    if n < 1000:
        hund, rest = divmod(n, 100)
        if n == 100:
            return "cien"
        return HUNDREDS[hund] + (" " + es_words(rest) if rest else "")
    thou, rest = divmod(n, 1000)
    head = "mil" if thou == 1 else es_words(thou) + " mil"
    return head + (" " + es_words(rest) if rest else "")


def digits_to_words(text: str) -> str:
    """'$5,000' -> 'cinco mil dolares', '72' -> 'setenta y dos', '300%' -> 'trescientos por ciento'."""
    def one(m: re.Match) -> str:
        raw = re.sub(r"[.,\s](?=\d{3}\b)", "", m.group(2))
        if not raw.isdigit() or int(raw) >= 1_000_000:
            return m.group(0)
        words = es_words(int(raw))
        return (words + " dolares" if m.group(1) else words) + (" por ciento" if m.group(3) else "")
    return re.sub(r"(\$)?(\d{1,3}(?:[.,\s]\d{3})+|\d+)(%)?", one, text)


def norm_tokens(text: str, aliases: dict[str, list[str]]) -> list[str]:
    """Lower, strip accents, digits to words, fold aliases (what STT hears for a name)."""
    text = unicodedata.normalize("NFD", text.lower())
    text = "".join(c for c in text if unicodedata.category(c) != "Mn")
    text = re.sub(r"#(?=\w)", "hashtag ", text)  # scribe writes the spoken "Hashtag" as #
    text = digits_to_words(text)
    for canon, heard in aliases.items():
        for h in sorted(heard, key=len, reverse=True):
            text = re.sub(r"\b" + re.escape(h.lower()) + r"\b", canon, text)
    tokens = re.sub(r"[^a-z0-9\s]", " ", text).split()
    return [FOLD.get(re.sub(r"ientas$", "ientos", t), re.sub(r"ientas$", "ientos", t)) for t in tokens]


def matches(script: str, heard: str, aliases: dict[str, list[str]]) -> tuple[bool, float]:
    want, got = norm_tokens(script, aliases), norm_tokens(heard, aliases)
    extra_fillers = [t for t in got if t in FILLERS and t not in want]
    ratio = difflib.SequenceMatcher(a=want, b=got).ratio()
    return (want == got or (ratio >= NUMBER_WORDS_OK and not extra_fillers)), ratio


def transcribe(path: Path, key: str, language: str) -> str:
    with path.open("rb") as fh:
        resp = requests.post(
            STT_URL,
            headers={"xi-api-key": key},
            data={"model_id": "scribe_v1", "language_code": language, "tag_audio_events": "false"},
            files={"file": (path.name, fh, "audio/mpeg")},
            timeout=120,
        )
    if resp.status_code != 200:
        raise RuntimeError(f"STT HTTP {resp.status_code}: {resp.text[:200]}")
    return resp.json().get("text", "")


def tts_text_from_caption(narration: str, remap: dict[str, str]) -> str:
    """remap is {tts_token: caption_token}: TTS says the first, captions read the second."""
    text = narration
    for tts_token, caption_token in remap.items():
        text = text.replace(caption_token, tts_token)
    return text


def restore_caption_words(words: list[dict[str, Any]], remap: dict[str, str]) -> list[dict[str, Any]]:
    restored = []
    for word in words:
        w = word["w"]
        for tts_token, caption_token in remap.items():
            w = w.replace(tts_token, caption_token)
        restored.append({**word, "w": w})
    return restored


def voice_scene(scene: dict, cfg: dict, key: str, dest: Path, language: str) -> dict:
    remap = cfg.get("remap", {})
    aliases = cfg.get("stt_aliases", {})
    tts_text = tts_text_from_caption(scene["narration"], remap)
    best = None
    for attempt in range(1, MAX_TRIES + 1):
        raw = eleven.tts_timed(tts_text, dest, key, voice=cfg["voice"], model=cfg["model"])
        heard = transcribe(dest, key, language)
        ok, ratio = matches(tts_text, heard, aliases)
        print(f"  {scene['id']} try{attempt}: {'MATCH' if ok else 'DIFF '} {ratio:.2f} | {heard}")
        words = restore_caption_words(raw, remap)
        if ok:
            return {"words": words, "tries": attempt, "heard": heard}
        if best is None or ratio > best[0]:
            best = (ratio, dest.read_bytes(), words, heard)
    ratio, data, words, heard = best
    dest.write_bytes(data)
    print(f"  {scene['id']} NO CLEAN TAKE after {MAX_TRIES}, kept best ratio {ratio:.2f}")
    return {"words": words, "tries": MAX_TRIES, "heard": heard, "unclean": True}


def main() -> int:
    ap = argparse.ArgumentParser(description="Voice every scene with STT verification.")
    ap.add_argument("--scene", action="append", default=[], help="only this scene id (repeatable, forces it)")
    ap.add_argument("--force", action="store_true", help="redo scenes that already have a take")
    args = ap.parse_args()

    cfg = json.loads((ROOT / "script" / "narration.json").read_text(encoding="utf-8"))
    language = load_json(ROOT / "episode.json", {}).get("language", "es")
    scenes = cfg["scenes"]
    known = {s["id"] for s in scenes}
    unknown = set(args.scene) - known
    if unknown:
        print(f"unknown scene id(s): {sorted(unknown)}", file=sys.stderr)
        return 1

    key = eleven.resolve_key()
    if not key:
        print("ELEVENLABS_API_KEY not found (env or talk2me/.env)", file=sys.stderr)
        return 1

    voice_dir = ROOT / "audio" / "voice"
    voice_dir.mkdir(parents=True, exist_ok=True)
    words_path = ROOT / "script" / "words.json"
    timing_path = ROOT / "script" / "timing.json"
    words_doc = load_json(words_path, {"scenes": []})
    timing_doc = load_json(timing_path, {})
    done = {e["id"] for e in words_doc.get("scenes", [])}

    for scene in scenes:
        sid = scene["id"]
        dest = voice_dir / f"{sid}.mp3"
        wanted = sid in args.scene or (not args.scene and (args.force or sid not in done or not dest.exists()))
        if not wanted:
            continue
        print(f"{sid}: {scene['narration']}")
        try:
            take = voice_scene(scene, cfg, key, dest, language)
        except Exception as exc:  # fail loud: a missing voice breaks the timeline
            print(f"voice.py FAILED on scene {sid}: {exc}", file=sys.stderr)
            return 1
        duration = ffprobe_duration(dest)
        if duration is None:
            print(f"voice.py FAILED: ffprobe cannot read {dest}", file=sys.stderr)
            return 1
        entry = {"id": sid, "words": take["words"], "duration": duration, "tries": take["tries"],
                 "heard": take["heard"], **({"unclean": True} if take.get("unclean") else {})}
        words_doc["scenes"] = [e for e in words_doc.get("scenes", []) if e["id"] != sid] + [entry]
        timing_doc[sid] = duration
        timing_doc["total"] = sum(v for k, v in timing_doc.items() if k not in ("total", "holds"))
        words_path.write_text(json.dumps(words_doc, ensure_ascii=False, indent=2), encoding="utf-8")
        timing_path.write_text(json.dumps(timing_doc, ensure_ascii=False, indent=2), encoding="utf-8")

    order = {s["id"]: i for i, s in enumerate(scenes)}
    words_doc["scenes"].sort(key=lambda e: order.get(e["id"], 999))
    words_path.write_text(json.dumps(words_doc, ensure_ascii=False, indent=2), encoding="utf-8")
    unclean = [e["id"] for e in words_doc["scenes"] if e.get("unclean")]
    print(f"VOICE total={timing_doc.get('total', 0):.2f}s scenes={len(words_doc['scenes'])}/{len(scenes)} "
          f"unclean={unclean or 'none'}")
    return 0 if not unclean else 2


if __name__ == "__main__":
    sys.exit(main())
