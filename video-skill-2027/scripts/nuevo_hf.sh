#!/usr/bin/env bash
# Crea un proyecto HyperFrames que renderiza sin CDN: GSAP y Three.js quedan como archivos locales.
# Uso: bash nuevo_hf.sh <carpeta> [portrait|landscape|square] [--three]
set -euo pipefail
DIR="${1:?Falta la carpeta. Uso: nuevo_hf.sh <carpeta> [portrait|landscape|square] [--three]}"
RES="${2:-portrait}"; THREE="${3:-}"
export HYPERFRAMES_SKIP_SKILLS=1 DO_NOT_TRACK=1
if [ -e "$DIR" ]; then echo "Ya existe $DIR; elige otra carpeta." >&2; exit 2; fi
mkdir -p "$(dirname "$DIR")"; cd "$(dirname "$DIR")"; N="$(basename "$DIR")"
npx --yes hyperframes init "$N" --example blank --non-interactive --resolution "$RES" >/dev/null
cd "$N"; mkdir -p lib
tomar() { # paquete, archivos...
  local pkg="$1" tmp; shift; tmp="$(mktemp -d)"
  (cd "$tmp" && npm pack "$pkg" --silent >/dev/null && tar xzf ./*.tgz)
  for f in "$@"; do cp "$tmp/package/$f" lib/; done
}
tomar gsap@3.15.0 dist/gsap.min.js
sed -i 's#https://cdn.jsdelivr.net/npm/gsap@[0-9.]*/dist/gsap.min.js#lib/gsap.min.js#' index.html
if [ "$THREE" = "--three" ]; then tomar three@0.170.0 build/three.module.min.js; fi
if grep -q 'cdn\.' index.html; then echo "Aviso: index.html todavía apunta a un CDN." >&2; fi
echo "Listo: $PWD"
echo "Revisa:    npx --yes hyperframes lint"
echo "Renderiza: npx --yes hyperframes render -o ../$N.mp4"
