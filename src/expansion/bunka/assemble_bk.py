#!/usr/bin/env python3
"""12/10 분카 새 카드 모음: bk*/out.jsonl + 검수 rev/bk*_fixed.jsonl(있으면 우선) + postfix_bk.json → final_bk.jsonl
usage: assemble_bk.py"""
import json, glob, os, sys, re
sys.path.insert(0, '/home/claude/work/expansion/tools')
from cardlib import make_hw
od = json.load(open('/home/claude/work/bunka/order_bk.json'))
need = {x['cid'] for x in od if x['cid'] >= 40000}
cards, src = {}, {}
def load(f, tag):
    for l in open(f, encoding='utf-8'):
        l = l.strip()
        if l.startswith('{'):
            c = json.loads(l)
            if c['id'] in need and (c['id'] not in cards or tag == 'rev'): cards[c['id']] = c; src[c['id']] = tag
for f in sorted(glob.glob('/home/claude/agents/bk[0-9]*/out.jsonl')): load(f, 'raw')
for f in sorted(glob.glob('/home/claude/work/bunka/rev/bk*_fixed.jsonl')): load(f, 'rev')
PF = '/home/claude/work/bunka/postfix_bk.json'
POST = json.load(open(PF, encoding='utf-8')) if os.path.exists(PF) else {}
for k, v in POST.items():
    if int(k) in cards: cards[int(k)].update(v)
# 분류: 한자+가나·가타카나가 섞인 명사(お直し·着こなし·在留カード …)는 '한자 1자·2자'가 아니라 일반 어휘(gen)
KAN = re.compile(r'[一-龥々〆ヶ]')
for c in cards.values():
    if c.get('c') in ('j1', 'j2') and any(not KAN.match(ch) for ch in c['w']): c['c'] = 'gen'
OKU = re.compile(r'\[お([^]|]+)\|((?!お)[^]]+)\]')
for c in cards.values():
    for e in c['e']: e['j'] = OKU.sub(r'お[\1|\2]', e['j'])
miss = sorted(need - set(cards)); bad = [(i, c['w']) for i, c in cards.items() if make_hw(c['w'], c['r'], c['kr']) is None]
with open('/home/claude/work/bunka/final_bk.jsonl', 'w', encoding='utf-8') as fo:
    for i in sorted(cards): fo.write(json.dumps(cards[i], ensure_ascii=False) + '\n')
print('need', len(need), 'have', len(cards), 'reviewed', sum(1 for v in src.values() if v == 'rev'), 'missing', miss, 'hw fail', bad)
