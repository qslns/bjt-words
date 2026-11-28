#!/usr/bin/env python3
"""앱 N3·N2 표제어 → UniDic 열쇠(낱말 하나 = (lemma, lForm, pos1) / 여러 토막 = 구) — 예문의 { } 구간과 표제어 자체를 형태소 분석"""
import sys, json, re, collections
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
D = json.load(open('/home/claude/work/build/data_app.json', encoding='utf-8'))
LV = [w for w in D['words'] if w.get('jl')]
B = load_bccwj()
SKIP = {'補助記号', '空白', '記号'}
def span_tokens(j):
    text, spans = plain_spans(j)
    T = toks(text); out = []
    for a, b in spans:
        tk = [t for t in T if t[7] < b and t[8] > a]
        aligned = bool(tk) and tk[0][7] == a and tk[-1][8] == b
        out.append((tk, aligned))
    return out
res = []
for w in LV:
    wc = re.sub(r'[〜～\s　]', '', w['w']); kr = h2k(re.sub(r'[〜～\s　()（）]', '', w['r']))
    affix = '〜' in w['w'] or '～' in w['w']
    direct = [t for t in toks(wc) if t[3] not in SKIP]
    ex = []
    for e in w['e']:
        for tk, al in span_tokens(e['j']): ex.append(([t for t in tk if t[3] not in SKIP], al))
    rec = {'id': w['id'], 'w': w['w'], 'r': w['r'], 'jl': w['jl'], 'jn': w['jn'], 'm': w['m'], 'c': w['c'], 'affix': affix,
           'direct': [t[:7] for t in direct], 'ex': [([t[:7] for t in tk], al) for tk, al in ex]}
    # 후보 열쇠들: 예문 구간이 토막 하나이고 딱 맞을 때
    exk = [tuple(tk[0][1:4]) for tk, al in ex if len(tk) == 1 and al]
    exn = [len(tk) for tk, al in ex]
    dk = tuple(direct[0][1:4]) if len(direct) == 1 else None
    flags = []
    if exk and len(exk) == len(ex) and len(set(exk)) == 1:
        key = exk[0]
        if dk and dk[:2] != key[:2]: flags.append('direct≠ex')
        rec['unit'] = 'suw'; rec['key'] = key
    elif exk and len(set(exk)) == 1 and dk and dk[:2] == exk[0][:2]:
        rec['unit'] = 'suw'; rec['key'] = exk[0]; flags.append('ex 일부만 한 토막')
    elif dk and not exk and all(n > 1 for n in exn) and not affix:
        # 예문에서는 여러 토막(활용·경어 꼴), 표제어 자체는 한 토막
        rec['unit'] = 'suw'; rec['key'] = dk; flags.append('direct만 한 토막')
    elif dk and exk and len(set(exk)) > 1:
        rec['unit'] = 'suw'; rec['key'] = dk if dk in exk else exk[0]; flags.append('ex 열쇠 여럿')
    elif exk and not dk and len(set(exk)) == 1 and len(exk) == len(ex):
        rec['unit'] = 'suw'; rec['key'] = exk[0]
    elif len(direct) > 1:
        rec['unit'] = 'phrase'; rec['seq'] = [tuple(t[1:4]) for t in direct]
        if exk: flags.append('ex는 한 토막:' + '/'.join(sorted({k[0] for k in exk})))
    elif dk:
        rec['unit'] = 'suw'; rec['key'] = dk; flags.append('direct뿐')
    else:
        rec['unit'] = '?'; flags.append('열쇠 못 정함')
    if rec['unit'] == 'suw':
        l, lf, p1 = rec['key']
        if lf != kr: flags.append(f'읽기≠({k2h(lf)})')
        rows = [d for d in B.get((l, lf), [])]
        rp = [d for d in rows if d['pos'].split('-')[0] == p1]
        rec['b_rows'] = len(rows); rec['b_pos_rows'] = len(rp)
        if not rows: flags.append('BCCWJ 없음')
        elif not rp: flags.append('BCCWJ 품사 다름:' + '/'.join(sorted({d['pos'].split('-')[0] for d in rows})))
        if kset(wc) and l != wc and not (kset(l) & kset(wc)): flags.append('lemma 한자 다름:' + l)
    rec['flags'] = flags; res.append(rec)
json.dump(res, open('/home/claude/work/freq/work/hw_keys.json', 'w', encoding='utf-8'), ensure_ascii=False)
C = collections.Counter(r['unit'] for r in res); print(C)
F = collections.Counter(re.sub(r'[:(].*', '', f) for r in res for f in r['flags']); print(F.most_common())
print('affix', sum(r['affix'] for r in res), 'affix suw', sum(r['affix'] and r['unit'] == 'suw' for r in res))
