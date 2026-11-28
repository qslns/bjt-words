#!/usr/bin/env python3
"""여러 토막 표제어(구) → 세는 틀: 토막마다 [lemma 전체, lForm, 고정 꼴의 가나(용언·조동사가 고정일 때)]. 끝 토막이 終止形 용언이면 활용 자유."""
import sys, json, re
sys.path.insert(0, '/home/claude/work/freq/work')
from common import tagger
R = json.load(open('/home/claude/work/freq/work/hw_keys2.json', encoding='utf-8'))
INFL = {'動詞', '形容詞', '助動詞'}
SKIP = {'補助記号', '空白', '記号'}
def seq(text):
    T = [n for n in tagger()(text) if n.feature.pos1 not in SKIP]
    out = []
    for i, n in enumerate(T):
        f = n.feature
        free = (i == len(T) - 1) and f.pos1 in INFL and (f.cForm or '').startswith('終止形')
        out.append([f.lemma or n.surface, f.lForm or '', None if (free or f.pos1 not in INFL) else (f.kana or n.surface)])
    return out
MANUAL_SUW = {20208, 20438, 20538, 1207}          # だます うなる おわん もうける → 낱말 하나로 따로
BOS = {20119, 1712, 1824, 1823, 1721, 1716, 1805}  # しまった そこで ところで ところが それと そのうえ ですから: 문장 첫머리만(접속사로 쓴 것)
NOTNEXT = {3736: ['も'], 20431: ['も'], 1721: ['も'], 1717: ['の']}   # なんで·今に·それと 뒤에 も가 오면 다른 말 · そのうちの(그중의)는 다른 뜻
SURF = {1368: {0: 'いけ'}, 1052: {2: 'いけ'}, 1262: {0: 'したがっ'}}   # 가나로 쓴 것만(行けない·従って와 구별)
EXTRA = {3365: ['申し訳ありません', '申し訳ございません'], 936: ['仕方がありません'], 1466: ['かもしれません'], 1368: ['いけません']}
P = []
for o in R:
    if o['unit'] != 'phrase' or o['id'] in MANUAL_SUW: continue
    wc = re.sub(r'[〜～\s　]', '', o['w'])
    alts = [seq(wc)] + [seq(x) for x in EXTRA.get(o['id'], [])]
    for a in alts:
        for i, t in enumerate(a): t.append(SURF.get(o['id'], {}).get(i))
    P.append({'id': o['id'], 'w': o['w'], 'alts': alts, 'bos': o['id'] in BOS, 'notnext': NOTNEXT.get(o['id'], [])})
json.dump(P, open('/home/claude/work/freq/work/patterns.json', 'w', encoding='utf-8'), ensure_ascii=False)

# ---- 빼기용 틀: 표제어 X가 '다른 카드(구·복합어)' 안에 든 횟수는 X의 빈도에서 뺌
NEG = {1029: ['つまらない'], 1261: [1262], 1629: ['役に立つ'], 1858: ['お願いします>2'], 2542: ['自動車'], 3691: ['誕生日'], 1762: ['地下鉄'], 20014: ['お疲れ様'],
       20305: ['飛行機', '飛行場'], 20570: ['大使館'], 3478: ['一生懸命'], 889: ['一生懸命'], 1641: ['郵便局'], 2540: [3173], 1413: ['奥さん', '奥様'], 1772: ['駐車場'],
       3629: ['天気予報'], 20806: ['公務員'], 3131: ['消しゴム'], 20334: ['交差点'], 20167: ['ボールペン'], 3721: ['図書館'], 20540: [20264], 3445: ['ガソリンスタンド'],
       20111: [20413], 20487: [3105], 3361: [3505], 21125: [20133], 770: ['ありがとうございます>1'], 2032: ['ご存じ']}
NP = {}; NEGMAP = {}
for tid, items in NEG.items():
    NEGMAP[tid] = []
    for it in items:
        if isinstance(it, int): NEGMAP[tid].append(it); continue
        text, _, cut = it.partition('>')
        pid = 'neg:' + text
        if pid not in NP:
            a = seq(text)
            if cut: a = a[:int(cut)]
            for t in a: t.append(None)
            NP[pid] = {'id': pid, 'w': text, 'alts': [a], 'bos': False, 'notnext': []}
        NEGMAP[tid].append(pid)
P += list(NP.values())
json.dump(P, open('/home/claude/work/freq/work/patterns.json', 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(NEGMAP, open('/home/claude/work/freq/work/negmap.json', 'w', encoding='utf-8'), ensure_ascii=False)
for p in NP.values(): print(p['id'], p['alts'][0])
print(len(P))
