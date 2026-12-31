"""Check offline review evidence. No inference, image generation or network access."""
import argparse
import hashlib
import json
import math
import re
import sys
import unicodedata
from pathlib import Path

AXES = ("anatomy", "physics", "references", "text", "prompt")
STATES = {"KILLED", "WOUNDED", "UNVERIFIABLE", "SURVIVES"}
SHAPE = "La silueta y la escala de las partes son coherentes antes y después del contacto o la edición."


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    d = {}
    for key, value in pairs:
        require(key not in d, f"Clave duplicada {key}")
        d[key] = value
    return d


def read_json(file):
    return json.loads(Path(file).read_text(encoding="utf-8"), object_pairs_hook=unique)


def keys(obj, fields, label):
    require(isinstance(obj, dict) and set(obj) == set(fields), f"Revisar campos de {label}")


def words(value):
    return isinstance(value, str) and bool(value.strip())


def strings(values):
    return isinstance(values, list) and all(words(s) for s in values)


def score(value):
    return type(value) in (int, float) and math.isfinite(value) and 0 <= value <= 10


def has_visual_header(h):
    """Reject obvious non-images. This is a signature check, never a decoder."""
    if len(h) < 16:
        return False
    if h.startswith(b"\x89PNG\r\n\x1a\n"):
        return h[8:16] == b"\x00\x00\x00\rIHDR" and len(h) >= 45
    if h.startswith((b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"II*\0", b"MM\0*",
                     b"BM", b"\xff\x0a", b"\x00\x00\x00\x0cJXL ")):
        return True
    if h[:4] == b"RIFF" and h[8:12] == b"WEBP":
        return True
    if h[4:8] == b"ftyp" and h[8:12] in (b"avif", b"avis", b"heic", b"mif1", b"heix"):
        return True
    return bool(re.match(br"\s*(?:<\?xml[^>]*>\s*)?<svg(?:\s|>)", h))


def digest_file(base, path, *, reference=False):
    if path is None:
        return None
    require(words(path), "Ruta vacía")
    src = base / path
    if not src.is_file() or not src.stat().st_size:
        return None
    digest = hashlib.sha256()
    with src.open("rb") as f:
        prefix = f.read(2048)
        require(has_visual_header(prefix) or (reference and prefix.startswith(b"%PDF-")),
                "Cabecera no reconocida. Revisar el original visualmente.")
        digest.update(prefix)
        for block in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def prepare(path):
    """Bind the prompt, claims, ordered references and output to a single review."""
    spec = read_json(path)
    keys(spec, ("image", "prompt", "references", "text", "claims"), "caso")
    require(words(spec["prompt"]), "Falta el pedido vigente")
    keys(spec["claims"], AXES, "ejes")
    require(spec["text"] is None or strings(spec["text"]), "Texto esperado inválido")
    require(isinstance(spec["references"], list), "Referencias inválidas")
    assets = {"image": digest_file(Path(path).parent, spec["image"])}
    parts = []
    for n, ref in enumerate(spec["references"], 1):
        keys(ref, ("file", "role", "parts"), f"R{n} (file, role, parts)")
        require(words(ref["role"]), f"Falta función de R{n}")
        names = ref["parts"]
        require(strings(names) and names, f"Falta inventario de R{n}")
        distinct = {s.strip().casefold() for s in names}
        require(len(distinct) == len(names), f"Piezas duplicadas en R{n}")
        parts.extend(f"R{n} · {name.strip()}" for name in names)
        assets[f"R{n}"] = digest_file(Path(path).parent, ref["file"], reference=True)
    payload = json.dumps([spec, assets], sort_keys=True, ensure_ascii=False, allow_nan=False)
    fingerprint = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    missing = [name for name, value in assets.items() if not value]
    report = dict(case_id=fingerprint, first_read="", blind_issues=None, export_check="", absence_check="", transcript=None,
                  reviewer="", independent=False, author_score=None, judge_score=None, axes={})
    for axis in AXES:
        tests = spec["claims"][axis]
        require(strings(tests) and len(set(tests)) == len(tests), f"Pruebas inválidas en {axis}")
        if axis in ("text", "prompt") or (axis == "references" and spec["references"]):
            require(tests, f"No se puede omitir {axis}")
        if axis == "references":
            expected = {f"R{n}" for n in range(1, len(spec["references"]) + 1)}
            found = set()
            for claim in tests:
                match = re.match(r"^(R[1-9][0-9]*)\s+\S", claim)
                require(match, "Iniciar cada prueba de referencia con R1, R2, etc. y un espacio")
                found.add(match.group(1))
            require(found == expected, "Cubrir cada referencia declarada sin agregar otras")
        entries = []
        for claim in tests:
            e = dict(claim=claim, verdict="", region="", expected="", seen="", action="")
            if axis == "physics":
                e.update(global_effect="", rival="", discriminant="")
            if axis == "references":
                e.update(unrequested_changes="")
            entries.append(e)
        if axis == "anatomy" and tests:
            entries.append(dict(claim=SHAPE, verdict="", region="", expected="", seen="", action="",
                                full_view="", anchor_a="", anchor_b="", projection=""))
        if axis == "references":
            for name in parts:
                entries.append(dict(claim=name, verdict="", region="", expected="", seen="", action=""))
        report["axes"][axis] = dict(score=None, na_reason="", tests=entries)
    return spec, report, missing


def normalize(lines):
    return [unicodedata.normalize("NFC", x) for x in lines]


def decide(spec, blank, missing, r):
    keys(r, blank, "dictamen")
    require(r["case_id"] == blank["case_id"], "Cambió el caso o el archivo. Repetir revisión.")
    keys(r["axes"], AXES, "evaluación")
    issues, pending = [], [f"Falta {name}" for name in missing]
    for field in ("first_read", "export_check", "absence_check"):
        if not words(r[field]):
            pending.append(f"Falta {field}")
    if r["blind_issues"] is None:
        pending.append("Falta registrar objeciones de la lectura ciega")
    else:
        require(strings(r["blind_issues"]), "Objeciones inválidas")
        issues.extend(f"Lectura ciega: {finding}" for finding in r["blind_issues"])
    require(type(r["independent"]) is bool, "Independencia inválida")
    if not r["independent"] or not words(r["reviewer"]):
        pending.append("Falta revisión independiente")
    for k in ("author_score", "judge_score"):
        if r[k] is None:
            pending.append(k)
        else:
            require(score(r[k]), f"Nota inválida en {k}")
            if r[k] < 9:
                pending.append(f"Sin acuerdo en {k}")
    if r["transcript"] is None:
        pending.append("Falta lectura de texto")
    else:
        require(strings(r["transcript"]), "Transcripción inválida")
        if spec["text"] is not None and normalize(r["transcript"]) != normalize(spec["text"]):
            issues.append("Texto diferente al solicitado")
    for axis in AXES:
        actual, base = r["axes"][axis], blank["axes"][axis]
        keys(actual, base, axis)
        seq = actual["tests"]
        require(isinstance(seq, list) and len(seq) == len(base["tests"]), f"Faltan pruebas en {axis}")
        if not seq:
            require(actual["score"] is None, f"No puntuar {axis} N/A")
            if not words(actual["na_reason"]):
                pending.append(f"Justificar N/A en {axis}")
            continue
        require(actual["na_reason"] == "", f"No corresponde N/A en {axis}")
        value = actual["score"]
        if value is None:
            pending.append(f"Nota de {axis}")
        else:
            require(score(value), f"Nota inválida de {axis}")
            if value < 9:
                issues.append(f"{axis} por debajo de 9")
        for i, (t, original) in enumerate(zip(seq, base["tests"]), 1):
            tag = f"{axis}[{i}]"
            keys(t, original, tag)
            require(t["claim"] == original["claim"], f"Cambió la prueba {tag}")
            v = t["verdict"]
            require(isinstance(v, str) and (v in STATES or not v), f"Estado inválido en {tag}")
            if not v or v == "UNVERIFIABLE":
                pending.append(f"{tag} sin verificar")
            elif v != "SURVIVES":
                issues.append(f"{tag} {v}")
            required = set(t) - {"action", "verdict", "claim"}
            if v != "SURVIVES":
                required.add("action")
            if not all(words(t[field]) for field in required):
                pending.append(f"{tag} evidencia incompleta")
            elif "anchor_a" in t and t["anchor_a"].strip().casefold() == t["anchor_b"].strip().casefold():
                pending.append(f"{tag} usar dos referencias de escala distintas")
    if "image" in missing:
        state = "PENDING"
    else:
        state = "REVISE" if issues else ("PENDING" if pending else "GO")
    return {"verdict": state, "issues": issues, "pending": pending, "case_id": blank["case_id"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    for name in ("init", "check"):
        p = subs.add_parser(name)
        p.add_argument("case", type=Path)
        if name == "check":
            p.add_argument("report", type=Path)
    a = parser.parse_args()
    try:
        spec, blank, missing = prepare(a.case)
        if a.mode == "init":
            if missing:
                print("Faltan insumos", ", ".join(missing), file=sys.stderr)
            result = blank
        else:
            result = decide(spec, blank, missing, read_json(a.report))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return {"GO": 0, "REVISE": 1, "PENDING": 2}.get(result.get("verdict"), 0)
    except (ValueError, OSError, OverflowError, RecursionError) as exc:
        print(json.dumps({"verdict": "PENDING", "error": str(exc)}, ensure_ascii=False))
        return 3


if __name__ == "__main__":
    sys.exit(main())
