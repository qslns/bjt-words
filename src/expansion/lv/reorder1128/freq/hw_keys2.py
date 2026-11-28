#!/usr/bin/env python3
"""v2: 앱 (표기, 읽기)를 기준으로 BCCWJ 목록에서 직접 찾고, 없을 때만 형태소 분석 결과를 씀"""
import sys, json, re, collections
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
B = load_bccwj()
R = json.load(open('/home/claude/work/freq/work/hw_keys.json', encoding='utf-8'))
MAN = json.load(open('/home/claude/work/freq/work/manual_keys.json', encoding='utf-8')) if __import__('os').path.exists('/home/claude/work/freq/work/manual_keys.json') else {}
AFX = ('接尾辞', '接頭辞')
out = []
for r in R:
    wc = re.sub(r'[〜～\s　]', '', r['w']); kr = h2k(re.sub(r'[〜～\s　()（）]', '', r['r']))
    o = {k: r[k] for k in ('id', 'w', 'r', 'jl', 'jn', 'm', 'c', 'affix')}
    o['wc'] = wc; fl = []
    m = MAN.get(str(r['id']))
    if m:
        o.update(m); o['how'] = 'manual'; out.append(o); continue
    rows = B.get((wc, kr), [])
    alt = None
    if not rows and wc.endswith('じる'):
        alt = (wc[:-2] + 'ずる', kr[:-2] + 'ズル'); rows = B.get(alt, [])
    if rows:
        lemma, lf = (alt or (wc, kr))
        pos = sorted({d['pos'].split('-')[0] for d in rows})
        if r['affix']:
            pa = [p for p in pos if p in AFX] or pos
            if not any(p in AFX for p in pos): fl.append('접사인데 접사 품사 없음:' + '/'.join(pos))
        else:
            pa = [p for p in pos if p not in AFX] or pos
            if all(p in AFX for p in pos): fl.append('접사 품사뿐:' + '/'.join(pos))
        o.update(unit='suw', lemma=lemma, lForm=lf, pos=pa, how='list')
        # 형태소 분석과 다르면 적어 둠(참고)
        if r.get('unit') == 'suw' and tuple(r['key'][:2]) != (lemma, lf): fl.append('분석기는 ' + r['key'][0] + '/' + k2h(r['key'][1]))
        if r.get('unit') == 'phrase': fl.append('분석기는 구')
    elif r.get('unit') == 'suw':
        l, lf, p1 = r['key']
        o.update(unit='suw', lemma=l, lForm=lf, pos=[p1], how='tok')
        if lf != kr: fl.append('읽기 다름:' + k2h(lf))
        if kset(wc) and not (kset(l) & kset(wc)) and l != wc: fl.append('lemma 한자 다름:' + l)
        fl += [f for f in r['flags'] if f.startswith(('direct≠ex', 'ex 열쇠 여럿', 'direct뿐', 'direct만'))]
    elif r.get('unit') == 'phrase':
        o.update(unit='phrase', seq=r['seq'], how='tok')
    else:
        o.update(unit='?', how='-'); fl.append('못 정함')
    o['flags'] = fl; out.append(o)
json.dump(out, open('/home/claude/work/freq/work/hw_keys2.json', 'w', encoding='utf-8'), ensure_ascii=False)
C = collections.Counter((o['unit'], o['how']) for o in out); print(C)
F = collections.Counter(re.sub(r':.*', '', f) for o in out for f in o.get('flags', [])); print(F.most_common())
if len(sys.argv) > 1:
    for o in out:
        fs = [f for f in o.get('flags', []) if f.startswith(tuple(sys.argv[1].split(',')))]
        if fs: print(f"{o['id']} {o['w']}({o['r']}) N{o['jl']}·{o['jn']} [{o['m'][:14]}] → {o.get('lemma')}/{k2h(o.get('lForm',''))}/{','.join(x[:2] for x in o.get('pos',[]))} | {';'.join(fs)}")
