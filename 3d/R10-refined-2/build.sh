#!/usr/bin/env bash
# Build the three R10-refined-2 files into a new directory next to the approved masters. Usage: bash build.sh NEW_DIR_INSIDE_3d
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$(realpath -m "${1:?new directory}")
b=${BLENDER:-blender}
mkdir -p "$out"
run() { "$b" -b --factory-startup --python-exit-code 1 -P "$here/$1" -- "${@:2}"; }
run shell.py "$out/R10-refined-2-shell.blend"
run bench.py "$out/R10-refined-2-bench.blend" "$out/bench-changes.json"
run assemble.py "$out/R10-refined-2-assembly.blend" "$out/R10-refined-2-shell.blend" "$out/R10-refined-2-bench.blend"
rm -f "$out"/*.blend1
