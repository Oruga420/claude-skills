#!/usr/bin/env python3
"""Graba con CosyVoice 3 todas las lineas del plan que aun no tienen archivo. Va dentro del entorno de CosyVoice.

  cd ~/estudio-anime/repos/cosyvoice
  python /ruta/a/voces.py /ruta/a/episodio.json [--modelo pretrained_models/Fun-CosyVoice3-0.5B] [--solo t02] [--rehacer]

La muestra de cada personaje (voz.ref) debe ser una voz propia, disenada o con permiso de su dueno, limpia y de pocos
segundos, y voz.ref_texto tiene que decir exactamente lo que se oye en ella.
"emocion" en un dialogo cambia la interpretacion: fuerte, suave, feliz, triste, enojado, lento, rapido.
"""
import argparse
import json
import sys
from pathlib import Path

SYS = "You are a helpful assistant."
# Instrucciones que trae el propio modelo en cosyvoice/utils/common.py (instruct_list).
EMO = {
    "fuerte": "Please say a sentence as loudly as possible.", "suave": "Please say a sentence in a very soft voice.",
    "feliz": "请非常开心地说一句话。", "triste": "请非常伤心地说一句话。", "enojado": "请非常生气地说一句话。",
    "lento": "请用尽可能慢地语速说一句话。", "rapido": "请用尽可能快地语速说一句话。",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--modelo", default="pretrained_models/Fun-CosyVoice3-0.5B")
    ap.add_argument("--solo", nargs="*", default=[])
    ap.add_argument("--rehacer", action="store_true")
    a = ap.parse_args()
    ruta = Path(a.plan).resolve()
    plan, raiz = json.loads(ruta.read_text(encoding="utf-8")), ruta.parent
    pers = {p["id"]: p for p in plan["personajes"]}
    cola = []
    for t in plan["tomas"]:
        if a.solo and t["id"] not in a.solo:
            continue
        for d in t.get("dialogos", []):
            fin = raiz / d["archivo"]
            if d["texto"].strip() and (a.rehacer or not fin.exists()):
                cola.append((pers[d["personaje"]], d, fin))
    if not cola:
        print("Nada por grabar.")
        return
    sys.path[:0] = [".", "third_party/Matcha-TTS"]
    import torch
    import torchaudio
    from cosyvoice.cli.cosyvoice import AutoModel

    cv = AutoModel(model_dir=a.modelo)
    for p, d, fin in cola:
        ref, emo = str(raiz / p["voz"]["ref"]), (d.get("emocion") or "").strip().lower()
        if emo and emo not in EMO:
            print(f"  '{emo}' no es una emocion del modelo ({', '.join(EMO)}); la digo normal")
        if emo in EMO:
            gen = cv.inference_instruct2(d["texto"], f"{SYS} {EMO[emo]}<|endofprompt|>", ref, stream=False)
        else:
            gen = cv.inference_zero_shot(d["texto"], f"{SYS}<|endofprompt|>{p['voz']['ref_texto']}", ref, stream=False)
        audio = torch.cat([x["tts_speech"] for x in gen], dim=1)
        fin.parent.mkdir(parents=True, exist_ok=True)
        torchaudio.save(str(fin), audio, cv.sample_rate)
        print(f"{d['archivo']}  {audio.shape[1] / cv.sample_rate:.2f} s  {p['id']}: {d['texto'][:60]}")


if __name__ == "__main__":
    main()
