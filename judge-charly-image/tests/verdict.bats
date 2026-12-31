#!/usr/bin/env bats
# Synthetic receipts exercise the gate, never the truth of a visual observation.
setup() {
  gate="$BATS_TEST_DIRNAME/../scripts/verdict.py"
  cd "$BATS_TEST_TMPDIR"
  python3 - <<'PY'
from base64 import b64decode
from pathlib import Path
png = b64decode("iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAFklEQVQI12P0qNvEwMDAxMDAwMDAAAARYAF81BvHEAAAAABJRU5ErkJggg==")
Path("output.png").write_bytes(png)
Path("ref.png").write_bytes(png)
PY
  cat > case.json <<'EOF'
{"image":"output.png","prompt":"Una figura lleva la caja de referencia. Texto ENVÍO 24 h.","text":["ENVÍO 24 h"],"references":[{"file":"ref.png","role":"caja","parts":["asa","tapa"]}],"claims":{"anatomy":["Mano"],"physics":["Peso"],"references":["R1 forma"],"text":["Rótulo"],"prompt":["Acción","Cantidad"]}}
EOF
  fill
}

fill() {
  python3 "$gate" init case.json > blank.json
  jq '.first_read="La figura transporta una caja" | .absence_check="No se ve otro apoyo" | .export_check="Vista completa y detalle a 1:1" |
    .transcript=["ENVÍO 24 h"] | .blind_issues=[] | .reviewer="mock" | .independent=true |
    .author_score=9 | .judge_score=9.5 | .axes[].score=9 |
    .axes[].tests[] |= (.region="centro" | .expected="señal de prueba" | .seen="señal de prueba" | .verdict="SURVIVES") |
    (.axes.anatomy.tests[] | select(has("full_view"))) += {"full_view":"brazo continuo","anchor_a":"muñeca","anchor_b":"codo","projection":"misma profundidad"} |
    (.axes.references.tests[] | select(has("unrequested_changes"))) += {"unrequested_changes":"sin agregados"} |
    .axes.physics.tests[] += {"global_effect":"hombro tenso","rival":"roza el asa","discriminant":"correa en tensión"}' blank.json > ok.json
}

check_edit() {
  jq "$1" ok.json > review.json
  run python3 "$gate" check case.json review.json
  [ "$status" -eq "$2" ]
  printf '%s' "$output" | jq -e --arg expected "$3" '.verdict == $expected' >/dev/null
}

@test "usage" {
  run python3 "$gate" --help
  [ "$status" -eq 0 ]
  [[ "$output" == *check* ]]
}
@test "missing arguments" {
  run python3 "$gate" check case.json
  [ "$status" -ne 0 ]
  [[ "$output" == *report* ]]
}
@test "a complete mock receipt can pass at the threshold" { check_edit '.' 0 GO; }
@test "empty template never passes" {
  run python3 "$gate" check case.json blank.json
  [ "$status" -eq 2 ]
}
@test "a failed grip vetoes all high scores" {
  check_edit '.axes.anatomy.tests[0] += {"verdict":"KILLED","action":"redibujar la muñeca"}' 1 REVISE
}
@test "an ambiguous action vetoes all high scores" {
  check_edit '.axes.physics.tests[0] += {"verdict":"WOUNDED","action":"mostrar el apoyo"}' 1 REVISE
}
@test "a physical verdict requires a rival and visible discriminant" {
  check_edit '.axes.physics.tests[0].rival=""' 2 PENDING
  check_edit '.axes.physics.tests[0].discriminant=""' 2 PENDING
  check_edit '.axes.physics.tests[0].global_effect=""' 2 PENDING
}
@test "one weak axis cannot be averaged away" { check_edit '.axes.anatomy.score=8.99' 1 REVISE; }
@test "an unresolved condition stays open" { check_edit '.axes.references.tests[0].verdict="UNVERIFIABLE"' 2 PENDING; }
@test "executor and reviewer both matter" {
  check_edit '.author_score=8' 2 PENDING
  check_edit '.judge_score=8' 2 PENDING
  check_edit '.independent=false' 2 PENDING
}
@test "unavailable source is not N/A" {
  rm ref.png
  fill
  check_edit '.' 2 PENDING
}
@test "edited image invalidates receipt" { echo changed >> output.png; check_edit '.' 3 PENDING; }
@test "edited reference invalidates receipt" { echo changed >> ref.png; check_edit '.' 3 PENDING; }
@test "edited request invalidates receipt" {
  sed 's/Una figura/Dos figuras/' case.json > new.json
  mv new.json case.json
  check_edit '.' 3 PENDING
}
@test "transcription keeps accents, quantities, spaces and duplicate lines" {
  check_edit '.transcript=["ENVIO 24 h"]' 1 REVISE
  check_edit '.transcript=["ENVÍO 42 h"]' 1 REVISE
  check_edit '.transcript=["ENVÍO 24h"]' 1 REVISE
  check_edit '.transcript += .transcript' 1 REVISE
}
@test "Unicode canonical equivalents match" { check_edit '.transcript=["ENVI\u0301O 24 h"]' 0 GO; }
@test "a forbidden watermark fails and unread text cannot pass" {
  jq '.text=[] | .prompt="Sin letras"' case.json > modified
  mv modified case.json
  fill
  check_edit '.transcript=["DEMO"]' 1 REVISE
  check_edit '.transcript=null' 2 PENDING
  check_edit '.transcript=[]' 0 GO
}
@test "a missing, rewritten or reordered claim invalidates review" {
  check_edit 'del(.axes.prompt.tests[1])' 3 PENDING
  check_edit '.axes.prompt.tests[1].claim="Otra"' 3 PENDING
  check_edit '.axes.prompt.tests |= reverse' 3 PENDING
}
@test "reject non-numeric scores and unknown states" {
  check_edit '.axes.physics.score=true' 3 PENDING
  check_edit '.judge_score=11' 3 PENDING
  check_edit '.axes.anatomy.tests[0].verdict="OK"' 3 PENDING
}
@test "reject duplicate object keys and extra fields" {
  sed 's/"independent": true/"independent": false, "independent": true/' ok.json > dup.json
  run python3 "$gate" check case.json dup.json
  [ "$status" -eq 3 ]
  check_edit '.checks_ignored=true' 3 PENDING
}
@test "an abstract design needs explicit N/A reasons" {
  jq '.references=[] | .claims.references=[] | .claims.anatomy=[] | .claims.physics=[] | .prompt="Tipografía ENVÍO 24 h" | .claims.prompt=["Composición"]' case.json > modified
  mv modified case.json
  fill
  check_edit '(.axes.anatomy,.axes.physics,.axes.references).score=null' 2 PENDING
  check_edit '(.axes.anatomy,.axes.physics,.axes.references) |= (.score=null | .na_reason="Tipografía sin referencias o escena")' 0 GO
}
@test "a missing image never passes" {
  rm output.png
  fill
  check_edit '.' 2 PENDING
}
@test "every declared reference needs its own inspection" {
  jq '.references+=[{"file":"output.png","role":"pose","parts":["silueta"]}]' case.json > modified
  run python3 "$gate" init modified
  [ "$status" -eq 3 ]
  jq '.claims.references+=["R2 postura"]' modified > case.json
  run python3 "$gate" init case.json
  [ "$status" -eq 0 ]
}
@test "no unsupported references" {
  jq '.claims.references+=["R10 otro"]' case.json > modified
  run python3 "$gate" init modified
  [ "$status" -eq 3 ]
}
@test "require export and negative checks" {
  check_edit '.absence_check="  "' 2 PENDING
  check_edit '.export_check=""' 2 PENDING
}
@test "arbitrary prose renamed as an image fails before review" {
  echo 'This file is not actually an image despite the extension.' > output.png
  run python3 "$gate" init case.json
  [ "$status" -eq 3 ]
  [[ "$output" == *Cabecera* ]]
}
@test "prompt veto on an invisible required gesture beats an uncertain anatomy" {
  check_edit '.axes.anatomy.tests[0] += {"verdict":"UNVERIFIABLE","action":"comprobar otro ángulo"} | .axes.prompt.tests[0] += {"verdict":"KILLED","action":"mostrar el gesto solicitado"}' 1 REVISE
}
@test "accept a PDF header only in the reference slot" {
  printf '%%PDF-1.7\nmock reference\n' > ref.png
  fill
  check_edit '.' 0 GO
  cp ref.png output.png
  run python3 "$gate" init case.json
  [ "$status" -eq 3 ]
}
@test "a correct grasp cannot excuse a distorted silhouette" {
  check_edit '.axes.anatomy.tests[-1] += {"verdict":"KILLED","seen":"El cuello alcanza el ancho de la mandíbula sin escorzo que lo explique","action":"reconstruir contorno"}' 1 REVISE
}
@test "geometry needs two different anchors, a wide read and a perspective check" {
  check_edit '.axes.anatomy.tests[-1].full_view=""' 2 PENDING
  check_edit '.axes.anatomy.tests[-1].anchor_a=" CODO "' 2 PENDING
  check_edit '.axes.anatomy.tests[-1].projection=""' 2 PENDING
  check_edit 'del(.axes.anatomy.tests[-1])' 3 PENDING
}
@test "every source must declare a nonempty inventory with unique parts" {
  for edit in 'del(.references[0].parts)' '.references[0].parts=[]' '.references[0].parts=["asa"," ASA "]'; do
    jq "$edit" case.json > bad.json
    run python3 "$gate" init bad.json
    [ "$status" -eq 3 ]
  done
}
@test "matching colors cannot excuse missing sleeves or different boots" {
  jq '.references[0]={"file":"ref.png","role":"uniforme","parts":["mangas","botas"]} | .claims.references=["R1 paleta"]' case.json > modified
  mv modified case.json
  fill
  jq -e '.axes.references.tests | map(.claim) == ["R1 paleta","R1 · mangas","R1 · botas"]' ok.json >/dev/null
  check_edit '.axes.references.tests[1] += {"seen":"brazos descubiertos","verdict":"KILLED","action":"restaurar mangas"}' 1 REVISE
  check_edit '.axes.references.tests[2] += {"verdict":"WOUNDED","action":"revisar corte de las botas"}' 1 REVISE
  check_edit 'del(.axes.references.tests[1])' 3 PENDING
  check_edit '.axes.references.tests[0].unrequested_changes=""' 2 PENDING
}
@test "natural occlusion can be documented but cannot be used to skip a part" {
  check_edit '.axes.references.tests[2].seen="El antebrazo tapa el centro. El borde de la tapa sigue el perfil de R1."' 0 GO
  check_edit '.axes.references.tests[2].seen=" "' 2 PENDING
  check_edit '.axes.references.tests[2] += {"verdict":"UNVERIFIABLE","action":"falta una vista de la tapa"}' 2 PENDING
}
@test "changing the inventory invalidates the original verdict" {
  jq '.references[0].parts[1]="correa"' case.json > modified
  run python3 "$gate" check modified ok.json
  [ "$status" -eq 3 ]
}
@test "unresolved visual objections veto perfect scores and silence is pending" {
  check_edit '.blind_issues=["El guante se lee como una pinza"] | .axes[].score=10 | .author_score=10 | .judge_score=10' 1 REVISE
  check_edit '.blind_issues=null' 2 PENDING
  check_edit '.blind_issues="ninguna"' 3 PENDING
}
@test "a newly reported regression invalidates earlier signoff" {
  jq '.claims.prompt+=["La figura conserva su silueta"]' case.json > modified
  run python3 "$gate" check modified ok.json
  [ "$status" -eq 3 ]
}
