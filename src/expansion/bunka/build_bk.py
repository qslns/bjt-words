#!/usr/bin/env python3
"""12/10 분카 칸 묶음: order_bk.json + 새 카드(final_bk.jsonl) → bk_data.json {order, cards(앱 꼴)}.
usage: build_bk.py OUT.json CARDS.jsonl [--tt TT.json] [--partial]   (--partial: 새 카드가 없으면 순서에서 뺌 — 시험용)"""
import sys, json, os
sys.path.insert(0, '/home/claude/work/expansion/tools')
from cardlib import make_hw, kj_of, strip_ruby
args = sys.argv[1:]; out = args[0]; partial = '--partial' in args
rest = [a for a in args[1:] if a != '--partial']
tts = []
if '--tt' in rest: i = rest.index('--tt'); tts = rest[i + 1:]; rest = rest[:i]
od = json.load(open('/home/claude/work/bunka/order_bk.json'))
D = json.load(open('/home/claude/work/build/data_app.json', encoding='utf-8')); W = D['words']
ids = {w['id'] for w in W}; heads = {}
for w in W: heads.setdefault(w['w'], w['id'])
tt = {}
for f in tts: tt.update(json.load(open(f, encoding='utf-8')))
cards = {}
for f in rest:
    if not os.path.exists(f): continue
    for l in open(f, encoding='utf-8'):
        if l.strip(): c = json.loads(l); cards[c['id']] = c
order, need = [], []
for x in od:
    cid = x['cid']
    if cid < 40000: assert cid in ids, cid; order.append(cid)
    elif cid in cards: order.append(cid); need.append(cid)
    elif partial: continue
    else: sys.exit('카드 없음: %d %s' % (cid, x['w']))
assert len(set(order)) == len(order)
for cid in need: heads.setdefault(cards[cid]['w'], cid)   # 분카에 들어가는 새 카드만(뺀 카드로 pr이 이어지지 않게)
outc, warn = [], []
for cid in need:
    c = cards[cid]
    hw = make_hw(c['w'], c['r'], c['kr'])
    if hw is None: sys.exit('hw 실패 %s %s' % (cid, c['w']))
    pr = []
    for p in c.get('pr', []):
        if isinstance(p, int): (pr.append(p) if p in ids or p in need else warn.append('pr 번호 없음 %s %s' % (cid, p)))
        elif p in heads and heads[p] != cid: pr.append(heads[p])
        else: warn.append('pr 못 찾음 %s %s' % (cid, p))
    es = [{'s': e['s'], 'j': e['j'], 'k': e['k'], 't': tt.get('%d-%d' % (cid, n)) or strip_ruby(e['j']), 'g': e['g']} for n, e in enumerate(c['e'])]
    outc.append({'id': cid, 'w': c['w'], 'r': c['r'], 'm': c['m'], 't': c['t'], 'c': c['c'], 'p': c['p'], 'y': c['y'], 'o': c['o'],
                 'hw': hw, 'ko': c['ko'], 'kj': kj_of(c['w']), 'kr': c['kr'], 'e': es, 'st': c['st'], 'pr': pr})
json.dump({'order': order, 'cards': outc, 'ver': '1210-' + str(len(order))}, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('bk order', len(order), 'new cards', len(outc), 'warn', len(warn)); [print(' ', w) for w in warn[:10]]
