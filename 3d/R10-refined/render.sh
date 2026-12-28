#!/usr/bin/env bash
# Realized cache, R11 validation, light-leak test and review renders. Usage: bash render.sh NEW_ABSOLUTE_DIR [REALIZED_R10_CACHE.blend]
set -eu
cd "$(dirname "$0")"
out=${1:?absolute path to a new directory}
[[ $out = /* && ! -e $out/cache.blend ]]
mkdir -p "$out"
b=${BLENDER:-blender}
"$b" -b --factory-startup --python-exit-code 1 -P assemble.py -- "$out/cache.blend" "$PWD/R10-refined-shell.blend" --realize
"$b" -b "$out/cache.blend" --python-exit-code 1 -P ../R11/validate.py -- "$out/validation.json"
"$b" -b "$out/cache.blend" --python-exit-code 1 -P ../R10/leaks.py -- "$out/leaks.json"
shot() { "$b" -b "$1" --python-exit-code 1 -P shots.py -- "$out/renders" "${@:2}"; }
shot "$out/cache.blend" 24 100 master rearforward driver passenger rearseat aft shellref exterior exteriorrear cutside doorsopen
shot "$out/cache.blend" 24 100 apillar bpillar cpillar gap doorline latch hinge rearbelt isofix
shot "$out/cache.blend" 40 100 starlight-night rearseat-night
shot "$out/cache.blend" 12 100 shellref-clay cutside-clay
if [[ -n ${2:-} ]]; then
  "$b" -b "$2" --python-exit-code 1 -P shots.py -- "$out/r10" 24 100 doorline
  "$b" -b "$2" --python-exit-code 1 -P ../R11/validate.py -- "$out/validation-r10.json"
fi
