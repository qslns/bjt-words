#!/usr/bin/env python3
"""앱 전체에서 같은 UniDic 열쇠(lemma, lForm)를 쓰는 표제어 묶음 → sibs.json {id: [다른 표제어 표기...]}"""
import json, re, sys, collections
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
D = json.load(open('/home/claude/work/build/data_app.json', encoding='utf-8'))
T = {o['id']: o for o in json.load(open(WK + '/targets.json', encoding='utf-8'))}
SKIP = {'補助記号', '空白', '記号'}
key = {}
for w in D['words']:
    wc = re.sub(r'[〜～\s　]', '', w['w'])
    if w['id'] in T:
        if T[w['id']]['kind'] == 'suw':
            b = T[w['id']]['b']; b = b[0] if isinstance(b, list) else b
            key[w['id']] = (b['lemma'], b['lForm'])
        continue
    tk = [n for n in tagger()(wc) if n.feature.pos1 not in SKIP]
    if len(tk) == 1: key[w['id']] = ((tk[0].feature.lemma or tk[0].surface).split('-')[0], tk[0].feature.lForm or '')
W = {w['id']: w for w in D['words']}
G = collections.defaultdict(list)
for i, k in key.items(): G[k].append(i)
out = {}
for k, ids in G.items():
    for i in ids:
        if i in T:
            s = sorted({re.sub(r'[〜～\s　]', '', W[j]['w']) for j in ids if j != i} - {T[i]['wc']})
            if s: out[i] = s
json.dump(out, open(WK + '/sibs.json', 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out))
