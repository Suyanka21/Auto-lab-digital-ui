#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
out=${1:?absolute path to a new output directory}
[[ $out = /* && ! -e $out ]]
mkdir -p "$out"/{before,lower}
run() {
    local file=$1 dir=$2
    shift 2
    "${BLENDER:-blender}" -b "$file" --python-exit-code 1 -P views.py -- "$dir" 24 100 "$@"
}
roof=R9-A-refined-headliner.blend
run ../R9-A/R9-A-headliner.blend "$out/before" pivot pocket-points
run "$roof" "$out" pivot pocket-points plan-clay plan-points quarter-clay opening-clay
run "$roof" "$out" primary-points driver-points passenger-points rear-points assembly cutdriver
run "$roof" "$out/lower" --lower primary-points
