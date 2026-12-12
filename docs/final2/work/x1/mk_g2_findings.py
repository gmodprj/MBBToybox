# G2 판정 문서(work/G2_FINDINGS.md)를 만든다. 입력: build\final2\logs\G2_cross_verdict.md(교차 지적의 사실 확인표).
# 사용: py -I -X utf8 mk_g2_findings.py  (저장소 루트는 이 파일에서 4단계 위)
import io, os, re, collections
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
SRC = os.path.join(ROOT, 'build', 'final2', 'logs', 'G2_cross_verdict.md')
OUT = os.path.join(ROOT, 'docs', 'final2', 'work', 'G2_FINDINGS.md')
# 이 세션의 최종 판정이 사실 확인표의 의견과 다른 줄(까닭 포함)
OV = {
    'V005': ('사용자 결정(U10)', '표식과 이름표 겹침을 어떻게 풀지(표식 숨김 / 이름표 끝에 붙임 / 그대로)'),
    'V007': ('기각', '엔진 알림 구역이 원본 메뉴 선택지 위에 뜨는 것. 자체가 더한 메뉴 줄 수는 설계(`rtc_patch.py:12`)'),
    'V008': ('기각', '원본 전투 직전 메뉴의 흐름(돌아가기 없음)을 그대로 따른 것'),
    'V023': ('기각', '키 이름은 엔진 문자열. 구분 기호는 취향'),
    'V028': ('사용자 결정(U10)', '밝은 하늘에서 위쪽 힌트 줄 뒤에 어두운 바탕판을 둘지'),
    'V035': ('사용자 결정(U10)', '양피지 화면 위에서 뜨는 알림의 글자색을 어둡게 바꿀지'),
    'V039': ('일부 확정', '받침이 정해진 낱말 뒤의 병기(지위 이름 뒤 `(으)로`, 조약 이름 뒤)는 고친다. 이름(`{s1}`) 뒤 병기는 앞선 검수의 결정(`test_oso.py:3129`)대로 둔다'),
    'V044': ('사용자 결정(U11)', '병영 합계를 탭별로 할지, 모든 탭 합으로 두고 머리에 밝힐지'),
    'V050': ('기각', '선전포고는 확인 창이 있고(R10의 위험 버튼 범위 밖), 즉시 건국은 치트 화면의 동작'),
    'V053': ('기각', '방향은 `우리가 … 준다`·`상대가 … 준다` 문구로 읽힌다. 가진 돈 표시는 취향'),
    'V054': ('기각', '금액이 버튼 이름에 적혀 있다. 대기일 표시는 취향(대기 중이면 알림이 까닭을 말한다)'),
    'V059': ('사용자 결정(U8)', 'G1b에서 올린 질문과 같다'),
    'V063': ('확정', 'DFES가 꺼져 있으면 현황 머리에 켜는 곳 한 줄(계획 6절 4항 `처음 쓰는 사람`)'),
    'V071': ('기각', '원본 스크립트가 자르기 전 값을 찍는다(저장 값은 −100). `docs/TROUBLESHOOTING.md`에 한 줄 적는다'),
    'V074': ('기각', '취향'),
    'V085': ('기각', '취향'),
    'V087': ('기각', '줄 라벨에 단위가 있고 버튼 폭이 좁다'),
    'V088': ('기각', '설계 주석의 적갈색 묶음 제목. `RULES2.md` R21에 예외로 적는다(문서)'),
    'V097': ('확정', '한 쪽짜리 설정 화면의 되돌리기 버튼 이름을 `기본값`으로 맞춘다(R21)'),
    'V036': ('게임 확인(2차)', '수정 전 게임 확인 2차에서 재현 조건을 가린다'),
}
rows = []
for l in io.open(SRC, encoding='utf-8'):
    if re.match(r'^\| *V\d+', l):
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) >= 11:
            rows.append(c[:11])
def final(c):
    if c[0] in OV:
        return OV[c[0]]
    op = c[9]
    if op.startswith('확정 권고(문서)'):
        return ('확정(문서)', '')
    if op.startswith('확정 권고'):
        return ('확정', '')
    if op.startswith('기각 권고(사실 아님)'):
        return ('기각(사실 아님)', '')
    if op.startswith('기각 권고'):
        return ('기각', '')
    return (op, '')
cnt = collections.Counter(); sect = collections.OrderedDict((k, []) for k in ('A', 'B', 'C'))
for c in rows:
    n = int(c[0][1:]); k = 'A' if n <= 33 else 'B' if n <= 76 else 'C'
    v, why = final(c); cnt[re.sub(r'\(U\d+\)', '', v)] += 1
    fix = c[10] if not why else (why + (' / ' + c[10] if v.startswith(('확정', '일부')) and c[10] not in ('-', '') else ''))
    sect[k].append('| %s | %s | %s | %s | %s | %s | %s | %s | %s | **%s** | %s |' % (c[0], c[1], c[2], c[3], c[4], c[5], c[6], c[7], c[8], v, fix))
HEAD = '| 번호 | 단위 | 지적 | 낸 곳 | 등급 | 사실 확인 | 자체/원본/엔진 | 규칙 | 같은 건 | 판정 | 까닭 또는 고칠 곳 |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n'
NAME = {'A': 'A. 전투 (전장 지휘·병사 AI)', 'B': 'B. 외교·중립 국가·야영 메뉴', 'C': 'C. 기사단 요새·병종 공방·그 밖'}
doc = io.open(os.path.join(os.path.dirname(__file__), 'g2_findings_head.md'), encoding='utf-8').read()
tail = io.open(os.path.join(os.path.dirname(__file__), 'g2_findings_tail.md'), encoding='utf-8').read()
tot = sum(cnt.values())
num = '| 판정 | 건 |\n| --- | --- |\n' + ''.join('| %s | %d |\n' % (k, v) for k, v in sorted(cnt.items(), key=lambda x: -x[1])) + '| 합 | %d |\n' % tot
body = ''.join('### %s\n\n%s%s\n\n' % (NAME[k], HEAD, '\n'.join(v)) for k, v in sect.items())
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(doc.replace('__NUM__', num).replace('__TABLE__', body) + tail)
print(tot, dict(cnt))
