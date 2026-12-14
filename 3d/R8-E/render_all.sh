#!/bin/bash
# One Blender process at a time (VM memory). Matched R4 / R8-E review set.
cd "$(dirname "$0")";B=${BLENDER:-/home/ubuntu/tools/blender-5.2.2-linux-x64/blender};S=${SAMPLES:-64}
for m in R4 E; do
 for v in front-reference three-quarter handle-release-closeup pocket-speaker-closeup release-trim-closeup realistic-material switch armrest; do
  t=$(date +%s);$B -b --python review.py -- $v renders/${m}_${v}.png $S mat $m >/dev/null 2>&1 || echo "FAIL $m $v";echo "$m $v mat $(( $(date +%s)-t ))s"
 done
 for v in front-reference three-quarter; do
  t=$(date +%s);$B -b --python review.py -- $v renders/${m}_${v}_clay.png $S clay $m >/dev/null 2>&1 || echo "FAIL $m $v clay";echo "$m $v clay $(( $(date +%s)-t ))s"
 done
done
