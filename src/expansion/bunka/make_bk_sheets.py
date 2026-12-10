#!/usr/bin/env python3
"""12/10 분카 칸: sel.json(고른 250) → 순서(order_bk.json) + 새 카드 시트(/home/claude/agents/bkN/sheet.json).
새 카드 번호 = 40001부터 읽기 가나순. usage: make_bk_sheets.py NWRITERS [--dry]"""
import sys, json, os, collections, importlib.util
args = sys.argv[1:]; sys.argv = sys.argv[:1] + ['list']
spec = importlib.util.spec_from_file_location('mjs', '/home/claude/work/jpt/cards/make_jx_sheets.py'); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
from cardlib import hira
NW = int(args[0]); dry = '--dry' in args
sel = json.load(open('/home/claude/work/bunka/sel.json'))
# 순서: 우선 1 → 나머지. 각 묶음 안은 갈래(F S L D)를 고르게 섞음(갈래 안은 후보 목록 순서)
def interleave(xs):
    by = collections.OrderedDict((t, [x for x in xs if x['th'] == t]) for t in 'FSLD')
    tot = {t: len(v) for t, v in by.items()}; took = {t: 0 for t in by}; out = []
    while len(out) < len(xs):
        t = min((t for t in by if took[t] < tot[t]), key=lambda t: ((took[t] + 0.5) / tot[t], 'FSLD'.index(t)))
        out.append(by[t][took[t]]); took[t] += 1
    return out
order = interleave([x for x in sel if x['pri'] == 1]) + interleave([x for x in sel if x['pri'] != 1])
assert len(order) == len(sel) == 250, len(order)
newx = [x for x in order if x['aid'] is None]
newx.sort(key=lambda x: (hira(x['r']), x['w']))
IDS = {x['w']: 40001 + i for i, x in enumerate(newx)}
for i, x in enumerate(order): x['no'] = i + 1; x['cid'] = x['aid'] if x['aid'] is not None else IDS[x['w']]
def card(x):
    kind, cat = M.guess_kind(x['w'])
    r = x['r']
    return {'id': IDS[x['w']], 'jn': x['no'], 'no': '분카 No.' + str(x['no']), 'w': x['w'], 'r': r, 'cat': cat, 'kind': kind, 'hint': x['hint'],
            'theme': {'F': '패션·봉제·소재', 'S': '학교', 'L': '일본 생활', 'D': '옷·작품을 말할 때'}[x['th']],
            'kanji': M.kinfo(x['w']), 'homophones': [h for h in M.byr[M.nr(r)] if not h.startswith(x['w'] + '(')][:6], 'note': ''}
cards = [card(x) for x in newx]
FIXH = {'繍': '수놓을 수', '裾': '옷자락 거', '襟': '옷깃 금', '麻': '삼 마'}   # 앱 한자 자료에 없는 한자(표준 훈음)
for c in cards:
    for k in c['kanji']:
        if k['h'] == '?' and k['c'] in FIXH: k['h'] = FIXH[k['c']]; k['note'] = '앱 한자 칸에 없는 한자'
miss = sorted({k['c'] for c in cards for k in c['kanji'] if k['h'] == '?'})
print('order', len(order), 'app', len(order) - len(newx), 'new', len(newx), collections.Counter(c['kind'] for c in cards), '훈음 없는 한자', ''.join(miss))
json.dump([{k: x[k] for k in ('no', 'cid', 'w', 'r', 'th', 'pri', 'aid')} for x in order], open('/home/claude/work/bunka/order_bk.json', 'w'), ensure_ascii=False, indent=0)
if dry: sys.exit()
cards.sort(key=lambda c: c['jn'])
per = -(-len(cards) // NW)
for k in range(NW):
    name = 'bk%d' % (k + 1); dd = '/home/claude/agents/' + name
    if os.path.exists(dd + '/sheet.json'): sys.exit('이미 있음: ' + name)
    os.makedirs(dd, exist_ok=True)
    ch = cards[k * per:(k + 1) * per]
    json.dump(ch, open(dd + '/sheet.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(name, len(ch), ' '.join(c['w'] for c in ch))
