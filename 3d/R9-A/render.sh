#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
out=${1:?pass a fresh absolute output directory}
mkdir -p "$out"
function run {
    "${BLENDER:-blender}" -b R9-A-headliner.blend --python-exit-code 1 -P review.py -- "$out" "$@"
}
run 24 100 --isolated secondary-points plan-points plan-clay quarter-clay quarter opening-clay opening reveal console visor grip
run 24 100 assembly forward side cabin driver-points passenger-points rear-points primary primary-points
run 24 100 cutdriver cutpassenger
