#!/bin/bash
# Context probes (one neighbour per process), context renders and cognac coupons; one Blender process at a time.
cd "$(dirname "$0")";B=${BLENDER:-/home/ubuntu/tools/blender-5.2.2-linux-x64/blender};S=${SAMPLES:-64}
for k in pair bench door cockpit rearC rearD; do
 t=$(date +%s);$B -b --python context.py -- probe probe_$k.json $k >/dev/null 2>&1 || echo "FAIL probe $k";echo "probe $k $(( $(date +%s)-t ))s"
done
for v in front_row front_pair_E front_pair_R4 rear_row cabin cabin_E overview; do
 case $v in cabin*|overview) R=--realize;; *) R=;; esac   # nine-master views exceed 7.8 GiB without realize (INSPECTION.md)
 t=$(date +%s);$B -b --python context.py -- render $v renders/context_$v.png $S $R >/dev/null 2>&1 || echo "FAIL render $v";echo "context $v $(( $(date +%s)-t ))s"
done
t=$(date +%s);$B -b --python context.py -- render front_pair_E renders/realize_check_front_pair_E.png $S --realize >/dev/null 2>&1 || echo "FAIL realize check";echo "realize-check $(( $(date +%s)-t ))s"
t=$(date +%s);$B -b --python probe_seat.py -- probe_seat.json >/dev/null 2>&1 || echo "FAIL probe_seat";echo "probe_seat $(( $(date +%s)-t ))s"
t=$(date +%s);$B -b --python coupons.py -- coupons >/dev/null 2>&1 || echo "FAIL coupons";echo "coupons $(( $(date +%s)-t ))s"
