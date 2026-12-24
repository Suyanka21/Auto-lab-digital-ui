#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
out=${1:?absolute path to new output directory}
[[ $out = /* ]]
blender=${BLENDER:-blender}
if [[ ${2:-} = --after-lab ]]; then
    [[ -f $out/lab.png ]]
else
    [[ ! -e $out ]]
    mkdir -p "$out"
    "$blender" -b --factory-startup --python-exit-code 1 -P lab.py -- "$out/lab.png"
fi
run() {
    "$blender" -b R9-B-headliner.blend --python-exit-code 1 -P views.py -- "$out" 24 100 "$@"
}
run field-night-off field-night-low field-night-medium field-night-high plan-night-medium
run field-raw-medium
run plan-day-off pile-day-off end-day-off opening-day-off reveal-day-off pod-day-off visor-day-off handle-day-off
run end-night-off end-night-medium quarter-night-medium
run plan-clay opening-clay
run primary-night-medium rear-night-medium driver-night-medium passenger-night-medium assembly-night-medium cutdriver-night-medium
run primary-day-off rear-day-off driver-day-off passenger-day-off assembly-day-off cutdriver-day-off
run aft-night-medium
run aft-day-off
