#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
out=${1:?absolute path to new output directory}
[[ $out = /* && ! -e $out ]]
mkdir -p "$out/before"
blender=${BLENDER:-blender}
run() { "$blender" -b "$1" --python-exit-code 1 -P shots.py -- "${@:2}"; }
new=R9-B-refined-headliner.blend
run ../R9-B/R9-B-headliner.blend "$out/before" exterior-day-off
run $new "$out" exterior-day-off opening-day-off reveal-day-off pod-day-off visor-day-off handle-day-off
run $new "$out" field-night-off field-night-low field-night-medium field-night-high plan-night-medium
run $new "$out" field-raw-medium
run $new "$out" plan-clay opening-clay
run $new "$out" primary-night-off primary-night-low primary-night-medium primary-night-high driver-night-medium passenger-night-medium rear-night-medium assembly-night-medium
run $new "$out" primary-day-off driver-day-off passenger-day-off rear-day-off assembly-day-off
run $new "$out" aft-night-medium
run $new "$out" aft-day-off
