#!/usr/bin/env python3
"""말뭉치 한 번 훑기: 낱말 수 uni[(lemma 전체, lForm, pos1, orthBase)] + 구 틀 수 ph[id]. usage: count_pass.py NAME [workers]"""
import sys, json, pickle, collections, os
from multiprocessing import Pool
WK = '/home/claude/work/freq/work'; CORP = '/home/claude/work/freq/corp'
SKIP = {'補助記号', '空白', '記号'}
def load_patterns():
    P = json.load(open(WK + '/patterns.json', encoding='utf-8')); idx = collections.defaultdict(list)
    for p in P:
        for a in p['alts']: idx[a[0][0]].append((p['id'], a, p['bos'], set(p['notnext'])))
    return idx
def work(args):
    name, lo, hi = args
    from fugashi import Tagger
    tg = Tagger(); idx = load_patterns()
    uni = collections.Counter(); ph = collections.Counter(); N = 0
    with open(f'{CORP}/{name}.txt', encoding='utf-8', errors='ignore') as f:
        for ln, line in enumerate(f):
            if ln < lo: continue
            if ln >= hi: break
            line = line.strip()
            if not line: continue
            if len(line) > 3000: line = line[:3000]
            T = []
            for n in tg(line):
                ft = n.feature
                T.append((ft.lemma or n.surface, ft.lForm or '', ft.pos1, ft.orthBase or n.surface, ft.kana or '', n.surface))
            for i, t in enumerate(T):
                if t[2] in SKIP: continue
                N += 1; uni[(t[0], t[1], t[2], t[3])] += 1
                c = idx.get(t[0])
                if c:
                    for pid, a, bos, nn in c:
                        if i + len(a) > len(T): continue
                        if bos and i > 0 and T[i - 1][2] not in SKIP: continue
                        ok = True
                        for j, (L, F, K, S) in enumerate(a):
                            x = T[i + j]
                            if x[0] != L or (F and x[1] != F) or (K is not None and x[4] != K) or (S is not None and x[5] != S): ok = False; break
                        if ok and nn and i + len(a) < len(T) and T[i + len(a)][0] in nn: ok = False
                        if ok: ph[pid] += 1
    return N, uni, ph
if __name__ == '__main__':
    name = sys.argv[1]; nw = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    nl = sum(1 for _ in open(f'{CORP}/{name}.txt', encoding='utf-8', errors='ignore'))
    step = (nl + nw - 1) // nw
    jobs = [(name, k * step, min(nl, (k + 1) * step)) for k in range(nw)]
    res = Pool(nw).map(work, jobs) if nw > 1 else [work(jobs[0])]
    N = sum(r[0] for r in res); uni = collections.Counter(); ph = collections.Counter()
    for r in res: uni.update(r[1]); ph.update(r[2])
    OUT = os.environ.get('CNT_OUT', WK)
    pickle.dump({'N': N, 'uni': dict(uni), 'ph': dict(ph), 'lines': nl}, open(f'{OUT}/cnt_{name}.pkl', 'wb'))
    print(name, 'lines', nl, 'tokens', N, 'types', len(uni), 'phrase hits', sum(ph.values()), flush=True)
