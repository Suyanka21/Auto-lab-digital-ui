#!/bin/bash
# Matched R4 / R8-F door views (review.py, saved R4 rig), one Blender process at a time.
cd "$(dirname "$0")";B=${BLENDER:-/home/ubuntu/tools/blender-5.2.2-linux-x64/blender};S=${SAMPLES:-96};mkdir -p renders
for m in R4 F; do
 for spec in front-reference:mat front-reference:clay three-quarter:mat three-quarter:clay realistic-material:mat switch:mat switch:clay switch-wide:mat lock:mat lock:clay; do
  v=${spec%%:*};k=${spec##*:};sfx=$([ $k = clay ] && echo _clay)
  t=$(date +%s);$B -b --python review.py -- $v renders/${m}_$v$sfx.png $S $k $m >/dev/null 2>&1 || echo "FAIL $m $v $k";echo "$m $v$sfx $(( $(date +%s)-t ))s"
 done
done
