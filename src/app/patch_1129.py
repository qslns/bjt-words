#!/usr/bin/env python3
"""11/29 N3·N2 순서 다시 매기기 + 사용 빈도 등급(S·A·B·C) 표시.
 - 단어 자료의 jg(등급)를 LNO에 실어 카드·목록 배지를 'N3' → 'N3 S' 식으로 (기본·BJT 배지는 그대로, 등급이 없는 자료면 예전처럼 'N3')
 - S급 배지는 BJT S처럼 채워서 표시(.t-L.t-S)
 - '이렇게 쓰세요'의 N3·N2 설명을 새 순서·등급 기준으로
usage: patch_1129.py [template]   (같은 파일에 두 번 돌려도 안전)"""
import sys
p = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/app/app2.tpl.html'
s = open(p, encoding='utf-8').read()
if 'JG.get(id)' in s: print('already patched'); sys.exit(0)
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:60])
    s = s.replace(old, new)
# 1) 등급을 LNO에
rep("LV.forEach(L => LORDER[L].forEach((id, i) => { if (!LNO.has(id)) LNO.set(id, {L, n: i + 1}); }));",
    "/* 11/29 jg = 일본어 전체 사용 빈도 등급(S·A·B·C, N3·N2 같은 기준). 없으면 표시 안 함 */\n"
    "const JG = new Map(W.filter(w => w.jg).map(w => [w.id, w.jg]));\n"
    "LV.forEach(L => LORDER[L].forEach((id, i) => { if (!LNO.has(id)) LNO.set(id, {L, n: i + 1, g: JG.get(id) || ''}); }));")
# 2) 배지
rep("""const l = LNO.get(id); if (l) out.push('<b class="tb-t t-L" title="JLPT N' + l.L + '">N' + l.L + '</b>');""",
    """const l = LNO.get(id); if (l) out.push('<b class="tb-t t-L' + (l.g === 'S' ? ' t-S' : '') + '" title="JLPT N' + l.L + (l.g ? ' · 사용 빈도 ' + l.g + '급' : '') + '">N' + l.L + (l.g ? ' ' + l.g : '') + '</b>');""")
# 3) S급 채움
rep(".t-L{border-color:var(--stamp);color:var(--stamp)}",
    ".t-L{border-color:var(--stamp);color:var(--stamp)}\n.t-L.t-S{background:var(--stamp);color:var(--on-stamp);border-color:var(--stamp)}")
# 4) 도움말
rep("""'<li><b>N3 · N2</b>: JLPT N3·N2 단어(기본 제외)를 중요한 것부터 500개씩. 앞 1,000개가 핵심이에요. BJT·기본과 겹치는 단어는 같은 카드라 기록이 같이 쌓여요.</li>'""",
    """'<li><b>N3 · N2</b>: JLPT N3·N2 단어(기본 제외)를 일본어에서 실제로 자주 쓰이는 순서대로 500개씩(대화·자막·웹·책·잡지·신문을 섞어서 셈). 표시의 <b>S·A·B·C</b>는 사용 빈도 등급이고 N3·N2가 같은 기준이에요: 100만 낱말에 S 50번 이상 · A 20번 이상 · B 10번 이상 · C 그보다 적음. BJT·기본과 겹치는 단어는 같은 카드라 기록이 같이 쌓여요.</li>'""")
open(p, 'w', encoding='utf-8').write(s)
print('patched', p)
