#!/usr/bin/env python3
"""11/29 N3·N2 새 순서(jn)와 사용 빈도 등급(jg)을 앱 자료에 넣기.
 입력: lv_scores_1129.json (단어마다 종합 빈도 F — 점수 계산은 freq/score3.py, 원자료는 저장소에 없음)
 하는 일: build/data_app.json 의 N3·N2 단어 jn·jg 갱신 · lv/lv_order.json 갱신(예전 번호는 jn_v3) · 기본·BJT·한자 순서는 건드리지 않음
 등급(100만 낱말당 F): S ≥ 50 · A ≥ 20 · B ≥ 10 · C < 10 — N3·N2 같은 기준
usage: apply_order.py [--dry]"""
import sys, json, shutil, os, collections
W = '/home/claude/work'; HERE = W + '/expansion/lv/reorder1128'
DATA = W + '/build/data_app.json'; ORD = W + '/expansion/lv/lv_order.json'
TH = [('S', 50.0), ('A', 20.0), ('B', 10.0)]
def grade(F):
    for g, t in TH:
        if F >= t: return g
    return 'C'
dry = '--dry' in sys.argv
SC = json.load(open(HERE + '/lv_scores_1129.json', encoding='utf-8'))['rows']
D = json.load(open(DATA, encoding='utf-8')); byid = {w['id']: w for w in D['words']}
O = json.load(open(ORD, encoding='utf-8'))
lv = {3: [], 2: []}
for r in SC:
    w = byid[r['id']]; assert w.get('jl') == r['lv'], r
    lv[r['lv']].append(r)
new = {}
for L in (3, 2):
    ids_app = {w['id'] for w in D['words'] if w.get('jl') == L}
    assert ids_app == {r['id'] for r in lv[L]}, (L, len(ids_app), len(lv[L]))
    rs = sorted(lv[L], key=lambda r: (-r['F'], byid[r['id']]['jn']))
    for i, r in enumerate(rs): new[r['id']] = (i + 1, grade(r['F']), r['F'], byid[r['id']]['jn'])
    print(f"N{L}: {len(rs)}개  등급 {dict(sorted(collections.Counter(grade(r['F']) for r in rs).items()))}  앞 1,000 안에서 바뀐 단어 {sum(1 for r in rs[:1000] if byid[r['id']]['jn'] > 1000)}개")
    for a, b in ((1, 1000), (1, 500), (1, 250)):
        if len(rs) >= b: print(f"   {a}~{b}번 등급 {dict(sorted(collections.Counter(grade(r['F']) for r in rs[a-1:b]).items()))}")
if dry: sys.exit(0)
# 백업(한 번만)
for p, b in ((DATA, W + '/build/data_app_pre1129.json'), (ORD, W + '/expansion/lv/lv_order_pre1129.json')):
    if not os.path.exists(b): shutil.copy(p, b)
before = {w['id']: (w.get('jl'), w.get('jn'), w.get('bn'), w.get('ord'), w.get('t')) for w in D['words']}
for w in D['words']:
    if w['id'] in new: w['jn'], w['jg'] = new[w['id']][0], new[w['id']][1]
# 안전 확인: 기본·BJT 순서(bn·ord·t)·급수(jl)·단어 수·한자 자료는 그대로
for w in D['words']:
    b = before[w['id']]; assert (w.get('jl'), w.get('bn'), w.get('ord'), w.get('t')) == (b[0], b[2], b[3], b[4]), w['id']
for L in (3, 2):
    js = sorted(w['jn'] for w in D['words'] if w.get('jl') == L); assert js == list(range(1, len(js) + 1)), L
json.dump(D, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
for k, L in (('n3', 3), ('n2', 2)):
    inapp = [x for x in O[k] if x['id'] in new]; rest = [x for x in O[k] if x['id'] not in new]
    for x in inapp:
        n, g, F, old = new[x['id']]; assert x['jn'] == old, x
        x['jn_v3'] = old; x['jn'] = n; x['F'] = F; x['jg'] = g
    inapp.sort(key=lambda x: x['jn'])
    for i, x in enumerate(rest): x['jn'] = len(inapp) + i + 1
    O[k] = inapp + rest
O['note_1129'] = "11/29 사용자 '신문용 말은 뒤로 · 일본어 전체 사용 빈도 순 · N3 S/N2 S 식 등급': 순서를 종합 빈도 F(대화·자막·대화문·예문·웹·책·잡지·신문·공문서)로 다시 매김. jn_v3 = 11/15~11/28 번호, F = 100만 낱말당 번, jg = 등급(S ≥ 50 · A ≥ 20 · B ≥ 10 · C). imp·wf·nz는 예전 식의 값(참고용). x:1(뺀 말)은 그대로 맨 뒤."
json.dump(O, open(ORD, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('written', DATA, ORD)
