#!/usr/bin/env python3
"""표제어마다 '무엇을 셀지' 정하기 → targets.json
 b: 목록(BCCWJ·CEJC) 열쇠 (lemma, lForm, pos들, sub) / t: 말뭉치 토큰 열쇠 / 구는 patterns.json
 own 방식: 'tok'(토큰 열쇠 그대로) · 'orthrho'(읽기가 갈리는 한자어 — 표기로 세고 BCCWJ 읽기 비율을 곱함) · 'form'(정해 준 표기만)"""
import sys, json, re, collections, os
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
D = json.load(open('/home/claude/work/build/data_app.json', encoding='utf-8'))
LV = [w for w in D['words'] if w.get('jl')]
B = load_bccwj()
PAT = {p['id']: p for p in json.load(open(WK + '/patterns.json', encoding='utf-8'))}
MAN = json.load(open(WK + '/manual_keys.json', encoding='utf-8')) if os.path.exists(WK + '/manual_keys.json') else {}
SKIP = {'補助記号', '空白', '記号'}; AFX = ('接尾辞', '接頭辞')
def ftoks(text):
    out = []; pos = 0
    for n in tagger()(text):
        s = n.surface; i = text.find(s, pos); i = pos if i < 0 else i
        f = n.feature
        out.append({'s': s, 'L': f.lemma or s, 'F': f.lForm or '', 'p': f.pos1, 'o': f.orthBase or s, 'a': i, 'b': i + len(s)})
        pos = i + len(s)
    return out
base = lambda L: L.split('-')[0] if L and not L.startswith('-') else L
subof = lambda L: (L.split('-', 1)[1] if '-' in L and not L.startswith('-') else '')
out = []
for w in LV:
    wc = re.sub(r'[〜～\s　]', '', w['w']); kr = h2k(re.sub(r'[〜～\s　()（）]', '', w['r']))
    affix = '〜' in w['w'] or '～' in w['w']
    o = {'id': w['id'], 'w': w['w'], 'wc': wc, 'r': w['r'], 'jl': w['jl'], 'jn': w['jn'], 'm': w['m'], 'affix': affix, 'flags': []}
    fl = o['flags']
    if str(w['id']) in MAN:
        o.update(MAN[str(w['id'])]); o['how'] = 'manual'; out.append(o); continue
    if w['id'] in PAT:
        o.update(kind='phrase', how='pattern'); out.append(o); continue
    # 형태소 분석: 표제어 자체 + 예문 { } 구간
    tk = collections.Counter()
    d = [t for t in ftoks(wc) if t['p'] not in SKIP]
    if len(d) == 1: tk[(d[0]['L'], d[0]['F'], d[0]['p'])] += 1
    for e in w['e']:
        text, spans = plain_spans(e['j']); T = ftoks(text)
        for a, b in spans:
            s = [t for t in T if t['a'] < b and t['b'] > a and t['p'] not in SKIP]
            if len(s) == 1 and s[0]['a'] == a and s[0]['b'] == b: tk[(s[0]['L'], s[0]['F'], s[0]['p'])] += 1
    o['tok'] = [[list(k), n] for k, n in tk.most_common()]
    rows = B.get((wc, kr), []); lemma, lf = wc, kr
    if not rows and wc.endswith('じる'):
        lemma, lf = wc[:-2] + 'ずる', kr[:-2] + 'ズル'; rows = B.get((lemma, lf), [])
    hira_hw = not kset(wc) and not re.fullmatch(r'[ァ-ヶー・]+', wc)
    tk_ok = [(k, n) for k, n in tk.most_common() if k[1] == kr and B.get((base(k[0]), k[1]))]
    if hira_hw and tk_ok and base(tk_ok[0][0][0]) != wc:
        # 히라가나 표제어: 문맥 분석이 준 (한자) lemma가 읽기까지 맞으면 그쪽
        (L, F, p), _ = tk_ok[0]
        lemma, lf = base(L), F; rows = B.get((lemma, lf), []); how = 'tok'
    elif rows:
        how = 'list'
    elif tk:
        (L, F, p), _ = tk.most_common(1)[0]
        lemma, lf = base(L), F; rows = B.get((lemma, lf), []); how = 'tok'
        if lf != kr: fl.append('읽기 다름:' + k2h(lf))
    else:
        o.update(kind='?', how='-'); fl.append('못 정함'); out.append(o); continue
    # sub(외래어 동형) 고르기
    subs = sorted({r['sub'] for r in rows})
    sub = None
    if len(subs) > 1:
        ts = [subof(L) for (L, F, p), n in tk.most_common() if base(L) == lemma and subof(L)]
        if ts and ts[0] in subs: sub = ts[0]
        else: fl.append('sub 못 고름:' + '/'.join(subs))
    rows2 = [r for r in rows if sub is None or r['sub'] == sub]
    pos = sorted({r['pos'].split('-')[0] for r in rows2})
    if affix:
        suf = w['w'].startswith(('〜', '～'))
        want = '接尾辞' if suf else '接頭辞'; never = '接頭辞' if suf else '接尾辞'
        pa = [p for p in pos if p == want] or [p for p in pos if p != never] or pos
        if want not in pos: fl.append('접사 품사 없음:' + '/'.join(pos))
    else:
        pa = [p for p in pos if p not in AFX] or pos
        if pos and all(p in AFX for p in pos): fl.append('접사 품사뿐')
    if not rows: fl.append('BCCWJ 없음')
    o.update(kind='suw', how=how, b={'lemma': lemma, 'lForm': lf, 'pos': pa, 'sub': sub})
    # 말뭉치 토큰 열쇠
    tsub = sub
    if how == 'tok':
        L = [k for k, n in tk.most_common() if base(k[0]) == lemma and k[1] == lf][0][0]; tsub = subof(L) or None
    o['t'] = {'lemma': lemma, 'lForm': lf, 'pos': pa, 'sub': tsub}
    own = 'tok'
    # 분석기가 앱 예문에서 이 표제어의 읽기를 다르게 본 적이 있으면(같은 lemma, 다른 lForm) → 표기로 세고 읽기 비율 곱하기
    if kset(wc) and not affix and not all(p in AFX for p in pa):
        mis = [k for k, n in tk.items() if base(k[0]) == lemma and k[1] != lf]
        if mis:
            own = 'orthrho'; fl.append('읽기 흔들림:' + '/'.join(sorted({k2h(k[1]) for k in mis})))
        oth = [k for k, n in tk.items() if base(k[0]) != lemma]
        if oth and how == 'list': fl.append('분석기 lemma:' + '/'.join(sorted({base(k[0]) for k in oth})))
    o['own'] = own
    out.append(o)
json.dump(out, open(WK + '/targets.json', 'w', encoding='utf-8'), ensure_ascii=False)
C = collections.Counter((o['kind'], o['how'], o.get('own', '')) for o in out); print(C)
F = collections.Counter(re.sub(r':.*', '', f) for o in out for f in o['flags']); print(F.most_common())
if len(sys.argv) > 1:
    for o in out:
        fs = [f for f in o['flags'] if f.startswith(tuple(sys.argv[1].split(',')))]
        if fs: print(f"{o['id']} {o['w']}({o['r']}) N{o['jl']}·{o['jn']} [{o['m'][:12]}] b={o.get('b')} | {';'.join(fs)}")
