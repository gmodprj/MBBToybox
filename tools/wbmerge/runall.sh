# 전체 시험 묶음. 사용: bash tools/wbmerge/runall.sh <로그 폴더> <체인 출력 폴더>
# 두 경로는 저장소 기준 상대 경로나 절대 경로(빈칸이 있어도 된다). 결과는 <로그 폴더>/summary.txt, 실패가 있으면 종료 코드 1.
# 체인 출력(chain.py)의 폴더를 입력으로 쓴다: 09_pctf(10단계 시험, --quick 판), base10b(11단계), base11(12단계), base12(14단계), base14(15단계),
# base15(16단계), base16(17단계), base17(18단계), base18(19단계), base19(20단계), base20(21단계), base21(22단계), base22(23단계), base23(24단계), base24(25단계), module(아이콘, 군단 명세, 기사단 깃발 검사). test_core.py는 입력 없이 해석기만, test_build_tools.py는 빌드·묶음·설치 스크립트를 본다.
# 시험 줄을 더하거나 빼면 EXPECT를 함께 고친다(건수가 다르면 실패로 끝난다. test_build_tools.py도 줄 수와 견준다).
EXPECT=67
[ $# -eq 2 ] && [ -n "$1" ] || { echo "사용: bash tools/wbmerge/runall.sh <로그 폴더> <체인 출력 폴더>" >&2; exit 2; }
cd "$(dirname "$0")/../.." || exit 2
[ -d "$2/base14" ] && [ -d "$2/module" ] || { echo "체인 출력이 아니다: $2" >&2; exit 2; }
L="$1"; B="$2"; B14="$B/base14"; B15="$B/base15"; B16="$B/base16"; B17="$B/base17"; B18="$B/base18"; B19="$B/base19"; B20="$B/base20"; B21="$B/base21"; B22="$B/base22"; B23="$B/base23"; B24="$B/base24"; mkdir -p "$L"
run(){ n=$1; shift; s=$(date +%s); timeout 3000 "$@" > "$L/$n.log" 2>&1; echo "$n exit=$? $(( $(date +%s)-s ))s" >> "$L/summary.txt"; }
P="py -I -X utf8"
: > "$L/summary.txt"
run oso $P tools/wbmerge/test_oso.py "$B15" &
run camp_layout $P tools/wbmerge/test_camp_layout.py "$B/26_banners" "$B/module" &
run order_banners $P tools/wbmerge/test_order_banners.py "$B/module" &
for t in omcs omcs_core omcs_army omcs_order omcs_ai omcs_gear omcs_siege omcs_lord omcs_cmd omcs_final; do run $t $P tools/wbmerge/test_$t.py "$B16" & done
run uis $P tools/wbmerge/test_uis.py "$B/base11" & run qst $P tools/wbmerge/test_qualis_stack.py "$B14" & run ptw $P tools/wbmerge/test_ptw_tweaks.py "$B/base10b" & run pctf $P tools/pctf/test_core.py & run tree $P tools/pctf/test_tree_cfg.py "$B/module" & run build_tools $P tools/wbmerge/test_build_tools.py & run port_features $P tools/wbmerge/test_port_features.py "$B/09_pctf" --quick &
wait
for t in sets cheat gmq pick orders eximp preset ckstat; do run oso_$t $P tools/wbmerge/test_oso_$t.py "$B15" & done
run omcs_preset $P tools/wbmerge/test_omcs_preset.py "$B16" & run ui_icons $P tools/wbmerge/test_ui_icons.py "$B/module" & run oso_late $P tools/wbmerge/test_oso_late.py "$B/module" & run latefix $P tools/wbmerge/test_latefix.py "$B/base12" &
for i in 0 1 2 3; do PART=4,$i run dfes$i $P tools/wbmerge/test_dfes.py "$B17" & done
run rtc $P tools/wbmerge/test_rtc.py "$B18" & run dpl $P tools/wbmerge/test_dpl.py "$B19" & run camp_menu $P tools/wbmerge/test_camp_menu.py "$B20" & run sai $P tools/wbmerge/test_sai.py "$B21" & run nfr $P tools/wbmerge/test_nfr.py "$B22" & run menu_group $P tools/wbmerge/test_menu_group.py "$B23" & run psos $P tools/wbmerge/test_psos.py "$B24" &
wait
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do MUT_STEP=12,$i run group$i $P tools/wbmerge/test_omcs_group.py "$B16" & done; wait
for i in 0 1 2 3 4 5 6 7 8 9 10 11; do MUT_STEP=12,$i run growth$i $P tools/wbmerge/test_omcs_growth.py "$B16" & done; wait
f=$(grep -c -v ' exit=0 ' "$L/summary.txt"); n=$(grep -c ' exit=' "$L/summary.txt")
echo ALLDONE >> "$L/summary.txt"
echo "묶음 밖 시험 4건(test_identity·test_semantic·test_port_items·test_port_resources)과 test_port_features 전수 판은 돌리지 않았다. 준비 절차: tools/wbmerge/README.md"
[ "$n" -eq "$EXPECT" ] || echo "시험 건수 $n이 기대 $EXPECT와 다르다"
echo "시험 ${n}건, 실패 ${f}건"; [ "$f" -eq 0 ] && [ "$n" -eq "$EXPECT" ]
