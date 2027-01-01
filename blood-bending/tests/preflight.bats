#!/usr/bin/env bats

SCRIPT="$BATS_TEST_DIRNAME/../scripts/preflight.mjs"

@test "preflight says NOT READY and exits 1 when blood is missing" {
  node_bin="$(command -v node)"
  run env -i PATH="$BATS_TEST_TMPDIR" HOME="$BATS_TEST_TMPDIR" "$node_bin" "$SCRIPT"
  [ "$status" -eq 1 ]
  [[ "$output" == *"NOT READY: blood is not installed"* ]]
}
