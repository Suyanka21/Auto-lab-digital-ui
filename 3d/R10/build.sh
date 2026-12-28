#!/usr/bin/env bash
# Build all three R10 files into a new directory next to the approved masters. Usage: bash build.sh NEW_DIR_INSIDE_3d
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out=$(realpath -m "${1:?new directory}")
b=${BLENDER:-blender}
mkdir -p "$out"
run() { "$b" -b --factory-startup --python-exit-code 1 -P "$here/$1" -- "${@:2}"; }
run shell.py "$out/R10-shell.blend"
run seats.py "$out/R10-front-seats.blend"
run assemble.py "$out/R10-assembly.blend" "$out/R10-shell.blend" "$out/R10-front-seats.blend"
rm -f "$out"/*.blend1
