#!/usr/bin/env python3
"""단어 kr(한자별 읽기)이 그 한자 항목의 음·훈 목록에 있는지 — 연탁·촉음·送り仮名 꼴은 허용. usage: kr_audit.py [DATA] [all|lv]"""
import json, sys, re, collections
D = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/build/data_app.json', encoding='utf-8'))
mode = sys.argv[2] if len(sys.argv) > 2 else 'lv'
K = D['kanji']
kata2hira = lambda s: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
DAK = dict(zip('かきくけこさしすせそたちつてとはひふへほ', 'がぎぐげござじずぜぞだぢづでどばびぶべぼ'))
HAN = dict(zip('はひふへほ', 'ぱぴぷぺぽ'))
def variants(r):
    out = {r}
    if r and r[0] in DAK: out.add(DAK[r[0]] + r[1:])
    if r and r[0] in HAN: out.add(HAN[r[0]] + r[1:])
    for x in list(out):
        if len(x) >= 2 and x[-1] in 'つちくき': out.add(x[:-1] + 'っ')
    return out
def readings(ch):
    k = K.get(ch)
    if not k: return None
    rs = set()
    for o in k.get('on', []): rs |= variants(kata2hira(o).replace('-', ''))
    for u in k.get('kun', []):
        u = u.replace('-', '')
        m = re.match(r'^([^()（）]*)[(（]([^()（）]*)[)）]$', u)
        if m:
            stem, oku = m.group(1), m.group(2)
            rs |= variants(stem)
            full = stem + oku
            rs |= variants(full)
            # 連用形: う단 → い단, る 떼기
            U2I = dict(zip('うくぐすつぬぶむる', 'いきぎしちにびみり'))
            if full[-1] in U2I: rs |= variants(full[:-1] + U2I[full[-1]])
            if full.endswith('る'): rs |= variants(full[:-1])
            if full.endswith('い'): rs |= variants(full[:-1])   # 형용사 어간(高 たか)
        else:
            rs |= variants(u)
    return rs
bad = collections.defaultdict(list)
for w in D['words']:
    if mode == 'lv' and not w.get('jl'): continue
    for ch, rd in w.get('kr') or []:
        if len(ch) != 1: continue
        rs = readings(ch)
        if rs is None: bad[(ch, rd, 'K에 없음')].append(w); continue
        if rd not in rs: bad[(ch, rd, '')].append(w)
print('안 맞는 (한자, 읽기)', len(bad))
for (ch, rd, why), ws in sorted(bad.items(), key=lambda x: -len(x[1])):
    k = K.get(ch, {})
    print(f"{ch} {rd} {why} | 음 {','.join(k.get('on', []))} 훈 {','.join(k.get('kun', []))} | " + ' '.join(f"{w['w']}({w['r']},N{w.get('jl','-')}·{w.get('jn','')})" for w in ws[:6]))
