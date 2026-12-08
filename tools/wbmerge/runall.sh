# 전체 시험 묶음. 사용: bash tools/wbmerge/runall.sh <로그 폴더> <체인 출력 폴더>
# 두 경로는 저장소 기준 상대 경로나 절대 경로(빈칸이 있어도 된다). 결과는 <로그 폴더>/summary.txt, 실패가 있으면 종료 코드 1.
# 체인 출력(chain.py)의 폴더를 입력으로 쓴다: 10_features(11단계 시험), 11_tweaks(12단계), 12_uis(14단계), base14(15단계),
# base15(16단계), base16(17단계), base17(18단계), base18(19단계), base19(20단계), base20(21단계), base21(22단계), base22(23단계), module(아이콘 검사). test_core.py는 입력 없이 해석기만, test_tree_cfg.py는 설치본을 읽는다.
cd "/e/Toybox's/MBB Toybox"
L="$1"; B="$2"; B14="$B/base14"; B15="$B/base15"; B16="$B/base16"; B17="$B/base17"; B18="$B/base18"; B19="$B/base19"; B20="$B/base20"; B21="$B/base21"; B22="$B/base22"; mkdir -p "$L"
run(){ n=$1; shift; s=$(date +%s); timeout 3000 "$@" > "$L/$n.log" 2>&1; echo "$n exit=$? $(( $(date +%s)-s ))s" >> "$L/summary.txt"; }
P="py -I -X utf8"
: > "$L/summary.txt"
run oso $P tools/wbmerge/test_oso.py "$B15" &
for t in omcs omcs_core omcs_army omcs_order omcs_ai omcs_gear omcs_siege omcs_lord omcs_cmd omcs_final; do run $t $P tools/wbmerge/test_$t.py "$B16" & done
run uis $P tools/wbmerge/test_uis.py "$B/11_tweaks" & run qst $P tools/wbmerge/test_qualis_stack.py "$B14" & run ptw $P tools/wbmerge/test_ptw_tweaks.py "$B/10_features" & run pctf $P tools/pctf/test_core.py & run tree $P tools/pctf/test_tree_cfg.py &
wait
for t in sets cheat gmq pick orders eximp preset ckstat; do run oso_$t $P tools/wbmerge/test_oso_$t.py "$B15" & done
run omcs_preset $P tools/wbmerge/test_omcs_preset.py "$B16" & run ui_icons $P tools/wbmerge/test_ui_icons.py "$B/module" & run latefix $P tools/wbmerge/test_latefix.py "$B/12_uis" &
for i in 0 1 2 3; do PART=4,$i run dfes$i $P tools/wbmerge/test_dfes.py "$B17" & done
run rtc $P tools/wbmerge/test_rtc.py "$B18" & run dpl $P tools/wbmerge/test_dpl.py "$B19" & run camp_menu $P tools/wbmerge/test_camp_menu.py "$B20" & run sai $P tools/wbmerge/test_sai.py "$B21" & run nfr $P tools/wbmerge/test_nfr.py "$B22" &
wait
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do MUT_STEP=12,$i run group$i $P tools/wbmerge/test_omcs_group.py "$B16" & done; wait
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do MUT_STEP=12,$i run growth$i $P tools/wbmerge/test_omcs_growth.py "$B16" & done; wait
f=$(grep -c -v ' exit=0 ' "$L/summary.txt"); n=$(grep -c ' exit=' "$L/summary.txt")
echo ALLDONE >> "$L/summary.txt"
echo "시험 ${n}건, 실패 ${f}건"; [ "$f" -eq 0 ]
