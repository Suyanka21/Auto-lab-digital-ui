#!/usr/bin/env bash
# Realized cache, R11 validation, light-leak test and review renders. Usage: bash render.sh NEW_ABSOLUTE_DIR
set -eu
cd "$(dirname "$0")"
out=${1:?absolute path to a new directory}
[[ $out = /* && ! -e $out/cache.blend ]]
mkdir -p "$out"
b=${BLENDER:-blender}
"$b" -b --factory-startup --python-exit-code 1 -P assemble.py -- "$out/cache.blend" "$PWD/R10-refined-2-shell.blend" "$PWD/R10-refined-2-bench.blend" --realize
"$b" -b "$out/cache.blend" --python-exit-code 1 -P ../R11/validate.py -- "$out/validation.json"
"$b" -b "$out/cache.blend" --python-exit-code 1 -P ../R10/leaks.py -- "$out/leaks.json"
"$b" -b "$out/cache.blend" --python-exit-code 1 -P ../R11/leaks_dense.py -- "$out/leaks-dense.json"
shot() { "$b" -b "$1" --python-exit-code 1 -P shots.py -- "$out/renders" "${@:2}"; }
shot "$out/cache.blend" 24 100 master rearforward driver passenger rearseat aft shellref exterior exteriorrear cutside doorsopen
shot "$out/cache.blend" 24 100 apillar bpillar cpillar gap gapdriver doorline rearbelt isofix isofixclose
shot "$out/cache.blend" 40 100 starlight-night rearseat-night
shot "$out/cache.blend" 12 100 shellref-clay cutside-clay isofixbody-clay
