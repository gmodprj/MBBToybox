# 12월 14일 전장 지휘 동작 재현

Dec 15, 2026 · @codex

[재검토 및 개선 계획](RTC_04_UI_UX_REVIEW.md) 2절의 근거다. 12월 14일 마지막 빌드 `build/final2/psos4/19_rtc`와 12월 15일 `06f01af`의 [test_rtc.py](../../tools/wbmerge/test_rtc.py)를 사용했다. 두 날짜의 RTC 생성기와 시험 코드는 같다. 시험용 가상 병사와 전투 상태를 사용하며 게임과 세이브를 열지 않는다.

## 관찰값

| 사례 | 입력 | 현재 출력 | 개선 후 기대값 |
| --- | --- | --- | --- |
| A1 | 병종 50·51·52 각 4명 중 50만 고르고 50% 나누기 | 대상 50, 병종 50 두 명 이동 | 유지 |
| A2 | 같은 배치에서 50과 51을 골라 50% 나누기 | 대상 0(전체), 병종 52 네 명과 51 두 명 이동 | 창을 열지 않고 사유 표시, 이동 0명 |
| B1 | 카드만 켬(16), 배정 트리거 4회 | 배정 호출 0회 | 유지 |
| B2 | 카드와 새 병사(80) | 두 번째에 1회, 최종 16 | 유지 |
| B3 | 카드와 배정 대기(144) | 첫 번째에 1회, 최종 16 | 유지 |
| B4 | 카드와 별도 명령(272), 선택(528), 둘 다(784) | 각각 4회, 끝까지 같은 상태 | 각각 0회 |
| B5 | 카드와 선택, 새 병사(592) | 첫 번째부터 4회, 최종 528 | 두 번째에 1회, 최종 528 |
| C1 | 명령 없이 300~315를 선택한 다음 316 일반 클릭 | 한도 알림, 선택 0개. 다시 클릭하면 316만 선택 | 첫 클릭에 316만 선택 |
| C2 | 같은 상태에서 316 Ctrl 추가 | 한도 알림, 300~315 유지 | 유지 |

**판정 범위** — A는 화면의 나누기 열기·확정 처리를 스크립트로 호출했다. 병사 위치를 같게 둬 에이전트 번호로 이동 순서가 정해진다. B는 들판 전투의 배정 트리거만 네 번 실행하고 스크립트 진입을 세었다. C는 목록에서 선택 후 지휘 명령을 내리기 전의 상태를 직접 만들었다. 화면상 클릭 적중률과 입력 지연, 프레임은 이 시험에서 알 수 없다.

## 다시 확인하는 방법

로컬 빌드가 있는 저장소에서 아래 코드를 `build/review_rtc_20261214.py`로 두고 루트에서 `py -I -B -X utf8 build/review_rtc_20261214.py`를 실행한다. 코드가 읽는 빌드는 Git에 포함되지 않는다. 수정한 생성기를 점검할 때는 새 빌드의 19단계 출력으로 경로를 바꾼다.

```python
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "tools" / "wbmerge"))
import test_rtc as t

R, KD, SP = t.R, t.R.KD, t.SP
out = str(root / "build" / "final2" / "psos4" / "19_rtc")
mod = t.H.Module(out, t.load_names(out))
raw = mod.mission_triggers("mst_lead_charge")[-len(R.TRIGGERS):]
trig = [(mod.sym(b[0]), mod.sym(b[1])) for _, b in raw]
frame = next(pair for pair in trig if "call_script rtc_fo_deal" in pair[1])

for picks in ((50,), (50, 51)):
    v = t.fresh(mod, trig)
    v.live = True
    v.g.update(rtc_dep=3, rtc_mkf=-1)
    for j in range(12):
        a = 200 + j
        v.body[a] = t.Pos()
        v.teams[a] = 1
        v.div[a] = v.cls[a] = v.aslot[(a, R.SLOT_DIV)] = 0
        v.atrp[a] = 52 - j // 4
    for trp in picks:
        v.run_script("rtc_kd_sel", 1, 0, trp, 1)
    v.run_script("rtc_un_click", 1, SP.Z_U)
    opened = v.aslot.get((v.player, SP.S_W), 0)
    who = v.aslot.get((v.player, SP.S_WHO), 0)
    if opened:
        v.run_script("rtc_un_click", 1, SP.Z_C + SP.C_OK)
    moved = [v.atrp[a] for a in range(200, 212) if v.div[a] != 0]
    print("A", picks, "opened", opened, "who", who, "moved", moved)

for flags in (16, 80, 144, 272, 528, 784, 592):
    v = t.fresh(mod, trig)
    v.g["rtc_fl"] = flags
    calls = []
    original = v.block

    def watch(ops, start, *args):
        if ops is v.scripts["rtc_fo_deal"] and start == 0:
            calls.append(step)
        return original(ops, start, *args)

    v.block = watch
    for step in range(1, 5):
        t.fire(v, frame)
    v.block = original
    print("B", flags, "called on", calls, "end", v.g["rtc_fl"])

def selected(v):
    slots = range(KD.KB, KD.KB + KD.KW * KD.KMAX, KD.KW)
    return [v.aslot[(v.player, b + KD.K_TRP)] for b in slots
            if v.aslot.get((v.player, b + KD.K_SEL))]

for ctrl in (0, 1):
    v = t.fresh(mod, trig)
    for n in range(300, 316):
        v.run_script("rtc_kd_sel", 1, 2, n, 1)
    assert len(selected(v)) == 16
    v.msgs = []
    v.run_script("rtc_kd_sel", 1, 2, 316, ctrl)
    print("C", ctrl, "selected", selected(v), "full", R.Q["k_full"] in v.msgs)
    if not ctrl:
        v.run_script("rtc_kd_sel", 1, 2, 316, 0)
        print("retry", selected(v))
```
