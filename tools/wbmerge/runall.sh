cd "/e/Toybox's/MBB Toybox"
B15=$2/base15; B16=$2/base16; L=$1; mkdir -p $L
run(){ n=$1; shift; s=$(date +%s); timeout 3000 "$@" > $L/$n.log 2>&1; echo "$n exit=$? $(( $(date +%s)-s ))s" >> $L/summary.txt; }
P="py -I -X utf8"
: > $L/summary.txt
run oso $P tools/wbmerge/test_oso.py $B15 &
for t in omcs omcs_core omcs_army omcs_order omcs_ai omcs_gear omcs_siege omcs_lord omcs_cmd omcs_final; do run $t $P tools/wbmerge/test_$t.py $B16 & done
run uis $P tools/wbmerge/test_uis.py & run qst $P tools/wbmerge/test_qualis_stack.py & run ptw $P tools/wbmerge/test_ptw_tweaks.py & run pctf $P tools/pctf/test_core.py & run tree $P tools/pctf/test_tree_cfg.py &
wait
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do MUT_STEP=12,$i run group$i $P tools/wbmerge/test_omcs_group.py $B16 & done; wait
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do MUT_STEP=12,$i run growth$i $P tools/wbmerge/test_omcs_growth.py $B16 & done; wait
echo ALLDONE >> $L/summary.txt
