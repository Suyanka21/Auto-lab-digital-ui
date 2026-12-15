#!/bin/bash
# R8-F audits, assembly probes, contacts, datums, cognac pads and all review renders; one Blender process at a time.
cd "$(dirname "$0")";B=${BLENDER:-/home/ubuntu/tools/blender-5.2.2-linux-x64/blender};S=${SAMPLES:-64};mkdir -p renders probes
run(){ local n=$1;shift;local t=$(date +%s);"$B" -b --python "$@" >/tmp/r8f_last.log 2>&1 || { echo "FAIL $n";tail -3 /tmp/r8f_last.log; };echo "$n $(( $(date +%s)-t ))s"; }
run audit validate.py -- audit.json
run audit_rebuild validate.py -- audit_rebuild.json --rebuild
run datums context.py -- datums datums.json
run contacts context.py -- contacts contacts.json
for A in frontF frontE rearC rearD; do for N in pair bench cockpit; do run probe_${A}_$N context.py -- probe probes/${A}_$N.json $A $N; done; done
for P in frontF:frontE frontF:rearC frontF:rearD frontE:rearC frontE:rearD rearC:rearD; do run probe_${P/:/_} context.py -- probe probes/${P/:/_}.json ${P%%:*} ${P##*:}; done
run coupons coupons.py -- coupons
SAMPLES=96 ./render_door.sh
for v in front_row front_pair_F front_pair_R4 front_pair_E rear_row driver_eye passenger_eye rear_eye cabin cabin_E overview contact_F contact_E gap_F gap_E plan elevation; do
 run ctx_$v context.py -- render $v renders/context_$v.png $S; done
for v in front_row front_pair_F cabin; do run clay_$v context.py -- render $v renders/context_${v}_clay.png $S --clay; done
for v in front_row front_pair_F front_pair_E driver_eye cabin; do run variant_$v context.py -- render $v renders/context_${v}_variant.png $S --variant; done
