"""공통: 토크나이저(UniDic lite) · 가나 변환 · BCCWJ/CEJC 목록 읽기"""
import json, re, csv, collections, pickle, os
from fugashi import Tagger
RAW = '/home/claude/work/freq/raw'; WK = '/home/claude/work/freq/work'
_t = None
def tagger():
    global _t
    if _t is None: _t = Tagger()
    return _t
h2k = lambda s: ''.join(chr(ord(c) + 0x60) if 'ぁ' <= c <= 'ゖ' else c for c in s)
k2h = lambda s: ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s)
is_kanji = lambda c: '一' <= c <= '鿿' or c in '々〆ヶ'
kset = lambda s: {c for c in s if '一' <= c <= '鿿'}
def lem(l):   # 'グループ-group' → 'グループ'
    return l.split('-')[0] if l and not l.startswith('-') else l
def toks(text):
    """[(surface, lemma, lForm, pos1, pos2, pos3, orthBase, start, end)]"""
    out = []; pos = 0
    for n in tagger()(text):
        s = n.surface
        i = text.find(s, pos)
        if i < 0: i = pos
        f = n.feature
        out.append((s, lem(f.lemma) if f.lemma else s, f.lForm or '', f.pos1, f.pos2, f.pos3, f.orthBase or s, i, i + len(s)))
        pos = i + len(s)
    return out
def plain_spans(j):
    out = []; spans = []; pos = 0; i = 0; st = None
    while i < len(j):
        ch = j[i]
        if ch == '{': st = pos; i += 1; continue
        if ch == '}':
            if st is not None: spans.append((st, pos))
            st = None; i += 1; continue
        if ch == '[':
            k = j.find('|', i); e = j.find(']', k)
            if k > 0 and e > 0:
                base = j[i + 1:k]; out.append(base); pos += len(base); i = e + 1; continue
        out.append(ch); pos += 1; i += 1
    return ''.join(out), spans
BREG = ['PB', 'PM', 'PN', 'LB', 'OW', 'OT', 'OP', 'OB', 'OC', 'OY', 'OV', 'OL', 'OM']
def load_bccwj():
    p = WK + '/bccwj_suw.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    idx = collections.defaultdict(list)   # (lemma, lForm) → [row dict]
    with open(RAW + '/bccwj/BCCWJ_frequencylist_suw_ver1_0.tsv', encoding='utf-8') as f:
        rd = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE); h = next(rd)
        ci = {n: i for i, n in enumerate(h)}
        for r in rd:
            d = {'rank': int(r[0]), 'lForm': r[1], 'lemma': r[2], 'pos': r[3], 'sub': r[4], 'wType': r[5], 'freq': int(r[6]), 'pmw': float(r[7])}
            for g in BREG:
                v = r[ci[g + '_pmw']]; d[g] = float(v) if v else 0.0
            idx[(r[2], r[1])].append(d)
    idx = dict(idx); pickle.dump(idx, open(p, 'wb')); return idx
CSIT = ['雑談', '用談・相談', '会議・会合', '授業・レッスン']
def load_cejc():
    p = WK + '/cejc_suw.pkl'
    if os.path.exists(p): return pickle.load(open(p, 'rb'))
    idx = collections.defaultdict(list)
    with open(RAW + '/cejc/cejc_suw_token.tsv', encoding='utf-8') as f:
        rd = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE); h = next(rd)
        ci = {n: i for i, n in enumerate(h)}
        for r in rd:
            d = {'rank': int(r[0]), 'lForm': r[1], 'lemma': r[2], 'pos': r[3], 'sub': r[4], 'wType': r[5], 'freq': int(r[6]), 'pmw': float(r[7])}
            for g in CSIT:
                v = r[ci[g + '_pmw']]; d[g] = float(v) if v else 0.0
            idx[(r[2], r[1])].append(d)
    idx = dict(idx); pickle.dump(idx, open(p, 'wb')); return idx
