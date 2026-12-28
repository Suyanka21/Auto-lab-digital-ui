#!/usr/bin/env bash
# Realized cache, interference and light-leak audits and the 27 review renders. Usage: bash render.sh NEW_ABSOLUTE_DIR
set -eu
cd "$(dirname "$0")"
out=${1:?absolute path to a new directory}
[[ $out = /* && ! -e $out/cache.blend ]]
mkdir -p "$out"
b=${BLENDER:-blender}
"$b" -b --factory-startup --python-exit-code 1 -P assemble.py -- "$out/cache.blend" "$PWD/R10-shell.blend" "$PWD/R10-front-seats.blend" --realize
"$b" -b "$out/cache.blend" --python-exit-code 1 -P audit.py -- "$out/clearance.json"
"$b" -b "$out/cache.blend" --python-exit-code 1 -P leaks.py -- "$out/leaks.json"
shot() { "$b" -b "$out/cache.blend" --python-exit-code 1 -P shots.py -- "$out/renders" "$@"; }
shot 28 100 master rearforward shellref driver passenger rearseat aft exterior exteriorrear cutside cutroof doorsopen starlight
shot 28 100 bpillar sill apillar gap mounts benchmount cpillar
shot 48 100 starlight-night rearseat-night driver-night
shot 12 100 master-clay shellref-clay rearforward-clay cutside-clay
