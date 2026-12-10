#!/usr/bin/env python3
"""12/10 21:43 사용자: '너무 어려운 단어는 필요없음. N2 수준이라곤 하나 그 이하로 추정' → 어려운 전문어·N1급 33개를 빼고 쉬운 학교·생활·옷 말 33개(전부 앱에 있던 카드)로 바꿈.
새 카드 번호는 그대로(make_bk_sheets.py를 다시 돌리면 번호가 바뀌므로 돌리지 말 것). order_bk_v1.json = 바꾸기 전."""
import json, collections, unicodedata
OUT = set('刺繍 縫製 裁断 製図 採寸 仮縫い 定番 原型 織物 審査 染色 受賞 色合い 配色 着丈 身頃 縫い代 裁つ 仕上がり ほつれる 手芸 講評 既製服 着こなし 衣替え 色落ち 型崩れ 傾向 価値 発想 原則 配布 各自'.split())
IN = [('上着','うわぎ','F'),('下着','したぎ','F'),('着物','きもの','F'),('飾る','かざる','F'),('柔らかい','やわらかい','D'),('細かい','こまかい','D'),
      ('乾く','かわく','L'),('洗剤','せんざい','L'),('講義','こうぎ','S'),('留学生','りゅうがくせい','S'),('予習','よしゅう','S'),('復習','ふくしゅう','S'),
      ('準備','じゅんび','S'),('連絡','れんらく','S'),('期間','きかん','S'),('参加','さんか','S'),('協力','きょうりょく','S'),('担当','たんとう','S'),
      ('行事','ぎょうじ','S'),('進学','しんがく','S'),('以内','いない','S'),('予約','よやく','L'),('給料','きゅうりょう','L'),('現金','げんきん','L'),
      ('交通費','こうつうひ','L'),('薬局','やっきょく','L'),('症状','しょうじょう','L'),('取り消す','とりけす','L'),('興味','きょうみ','D'),('将来','しょうらい','D'),
      ('目標','もくひょう','D'),('努力','どりょく','D'),('学ぶ','まなぶ','D')]
assert len(OUT) == len(IN) == 33, (len(OUT), len(IN))
od = json.load(open('/home/claude/work/bunka/order_bk_v1.json'))
assert OUT <= {x['w'] for x in od}, OUT - {x['w'] for x in od}
d = json.load(open('/home/claude/work/build/data_app.json', encoding='utf-8'))
hira = lambda s: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
byw = collections.defaultdict(list)
for w in d['words']: byw[unicodedata.normalize('NFKC', w['w'])].append(w)
ins = []
for w, r, th in IN:
    m = [x for x in byw[w] if hira(x['r']) == r]
    assert m, w
    assert w not in {x['w'] for x in od}, w
    ins.append({'w': w, 'r': r, 'th': th, 'pri': 2, 'aid': m[0]['id'], 'cid': m[0]['id']})
def interleave(xs):
    by = collections.OrderedDict((t, [x for x in xs if x['th'] == t]) for t in 'FSLD')
    tot = {t: len(v) for t, v in by.items()}; took = {t: 0 for t in by}; out = []
    while len(out) < len(xs):
        t = min((t for t in by if took[t] < tot[t]), key=lambda t: ((took[t] + 0.5) / tot[t], 'FSLD'.index(t)))
        out.append(by[t][took[t]]); took[t] += 1
    return out
t1 = [x for x in od if x['pri'] == 1 and x['w'] not in OUT]
t2 = interleave([x for x in od if x['pri'] != 1 and x['w'] not in OUT] + ins)
new = t1 + t2
assert len(new) == 250 and len({x['cid'] for x in new}) == 250
for i, x in enumerate(new): x['no'] = i + 1
json.dump([{k: x[k] for k in ('no', 'cid', 'w', 'r', 'th', 'pri', 'aid')} for x in new], open('/home/claude/work/bunka/order_bk.json', 'w'), ensure_ascii=False, indent=0)
print('order', len(new), '앞(우선1)', len(t1), '새 카드', sum(1 for x in new if x['cid'] >= 40000), collections.Counter(x['th'] for x in new))
