#!/usr/bin/env python3
"""표제어마다 자료별 빈도(백만 낱말당) → freq_table.json  (v2: 같은 lemma를 쓰는 표제어끼리 표기로 나눔 · 다른 카드 안에 든 횟수 빼기)"""
import sys, json, re, pickle, collections, csv, math
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
T = json.load(open(WK + '/targets.json', encoding='utf-8'))
SIB = {int(k): v for k, v in json.load(open(WK + '/sibs.json', encoding='utf-8')).items()}
NEGMAP = {int(k): v for k, v in json.load(open(WK + '/negmap.json', encoding='utf-8')).items()}
PAT = {str(p['id']): p for p in json.load(open(WK + '/patterns.json', encoding='utf-8'))}
B = load_bccwj(); C = load_cejc()
CORP = ['nucc', 'bsd', 'jdd', 'rpc', 'jmw', 'tatoeba', 'jesc', 'opensub', 'cc100']
base = lambda L: L.split('-')[0] if L and not L.startswith('-') else L
subof = lambda L: (L.split('-', 1)[1] if '-' in L and not L.startswith('-') else '')
CNT = {}; IDX = {}; LIDX = {}
for c in CORP:
    d = pickle.load(open(f'{WK}/cnt_{c}.pkl', 'rb')); CNT[c] = d
    ix = collections.defaultdict(list); lx = collections.defaultdict(list)
    for (L, F, p, o), n in d['uni'].items():
        ix[(base(L), F)].append((subof(L), p, o, n)); lx[base(L)].append((F, subof(L), p, o, n))
    IDX[c] = ix; LIDX[c] = lx
need = {(o['wc'], h2k(re.sub(r'[〜～\s　()（）]', '', o['r']))) for o in T if o['kind'] == 'phrase'}
LUW = collections.defaultdict(list)
with open(RAW + '/bccwj/BCCWJ_frequencylist_luw2_ver1_0.tsv', encoding='utf-8') as f:
    rd = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE); h = next(rd); ci = {n: i for i, n in enumerate(h)}
    for r in rd:
        if (r[2], r[1]) in need:
            d = {'pos': r[3], 'pmw': float(r[7])}
            for g in BREG:
                v = r[ci[g + '_pmw']]; d[g] = float(v) if v else 0.0
            LUW[(r[2], r[1])].append(d)
RHO_W = {'白髪': 0.85, '年月': 0.5, '下品': 0.98, '上品': 0.98, '近々': 0.8, '船便': 0.9, '碑': 0.9}
def aslist(x): return x if isinstance(x, list) else [x]
def rows_of(idx, k):
    return [r for r in idx.get((k['lemma'], k['lForm']), []) if (not k.get('pos') or r['pos'].split('-')[0] in k['pos']) and (k.get('sub') is None or r['sub'] == k['sub'])]
def toks_of(c, o):
    for k in aslist(o['t']):
        for sub, p, orth, n in IDX[c].get((k['lemma'], k['lForm']), []):
            if k.get('pos') and p not in k['pos']: continue
            if k.get('sub') is not None and sub != k['sub']: continue
            yield orth, n
def split_orth(c, o):
    """(mine, other, kana, total): 한자 표기는 '가장 가까운 표제어'의 것으로"""
    wc = o['wc']; wk = kset(wc); sib = [] if o.get('nosib') else SIB.get(o['id'], []); sk = [(s, kset(s)) for s in sib if kset(s)]
    mine = other = kana = tot = 0.0
    for orth, n in toks_of(c, o):
        tot += n; ko = kset(orth)
        if not ko: kana += n; continue
        if orth == wc: mine += n; continue
        if any(orth == s for s, _ in sk): other += n; continue
        me = len(ko & wk); best = max([len(ko & k2) for _, k2 in sk], default=0)
        if not wk:                      # 나는 가나 표제어: 형제 한자가 든 표기만 남의 것
            if best > 0: other += n
            else: mine += n
        elif me > best: mine += n
        elif me == best and me > 0: mine += n / 2; other += n / 2
        else: other += n
    return mine, other, kana, tot
def own_count(c, o, pooled=None):
    mine, other, kana, tot = split_orth(c, o)
    wk = kset(o['wc']); sib = [] if o.get('nosib') else SIB.get(o['id'], [])
    if not wk: return mine + kana                                   # 가나 표제어: 가나 표기는 전부 내 것
    if any(not kset(s) for s in sib): return mine                   # 가나 형제 카드가 있으면 가나 표기는 그 카드 것
    pm, po = pooled if pooled else (mine, other)
    if po <= 0: return mine + kana                                  # 한 낱말 한 표기: 가나 표기도 내 것
    sh = pm / (pm + po)
    if sh > 0.85: return mine + kana * sh                           # 다른 한자 표기가 드묾(이체자 수준): 가나도 거의 내 것
    return mine + min(kana * sh, mine)                              # 여러 한자가 묶인 lemma: 가나는 몫대로, 내 한자 표기 수를 넘지 않게
def key_match(tok, o):
    L, F = tok[0], tok[1]
    return any(base(L) == k['lemma'] and F == k['lForm'] for k in aslist(o['t']))
res = []
for o in T:
    rec = {'id': o['id'], 'w': o['w'], 'r': o['r'], 'jl': o['jl'], 'jn': o['jn'], 'm': o['m'], 'kind': o['kind'], 'own': o.get('own', ''), 'affix': o['affix'], 'notes': []}
    src = {}
    if o['kind'] == 'fixed':
        for s in BREG + ['CEJC', 'BCCWJ'] + CORP: src[s] = o['pmw']
        rec['src'] = src; rec['cnt'] = {}; res.append(rec); continue
    if o['kind'] == 'phrase':
        P = {c: CNT[c]['ph'].get(o['id'], 0) for c in CORP}
        for c in CORP: src[c] = P[c] / CNT[c]['N'] * 1e6
        rec['cnt'] = P
        lr = LUW.get((o['wc'], h2k(re.sub(r'[〜～\s　()（）]', '', o['r']))), [])
        if lr:
            for g in BREG: src[g] = sum(r[g] for r in lr)
            src['BCCWJ'] = sum(r['pmw'] for r in lr); rec['notes'].append('BCCWJ 長単位'); rec['luw_pos'] = sorted({r['pos'].split('-')[0] for r in lr})
        # 구를 이루는 낱말(조사·조동사 빼고)의 짧은 단위 빈도 = 이 구의 빈도가 넘을 수 없는 위쪽 한계. 자료(레지스터)별로 남겨 둠
        ub = []
        for tok in PAT[str(o['id'])]['alts'][0]:
            kb = (base(tok[0]), tok[1]); rb = B.get(kb, []); rc = C.get(kb, [])
            if not rb or all(r['pos'].split('-')[0] in ('助詞', '助動詞') for r in rb): continue
            d = {g: sum(r[g] for r in rb) for g in BREG}; d['CEJC'] = sum(r['pmw'] for r in rc); d['lemma'] = kb[0]
            # 이 낱말이 나온 것 중 이 구 안에 든 비율(직접 센 말뭉치에서): 글 = cc100+tatoeba, 말 = 나머지
            cw = sum(n for c in ('cc100', 'tatoeba') for _, _, _, n in IDX[c].get(kb, [])); pw = sum(P[c] for c in ('cc100', 'tatoeba'))
            cs = sum(n for c in CORP if c not in ('cc100', 'tatoeba') for _, _, _, n in IDX[c].get(kb, [])); ps = sum(P[c] for c in CORP if c not in ('cc100', 'tatoeba'))
            d['exW'] = (pw / cw) if cw >= 20 else None; d['exS'] = (ps / cs) if cs >= 20 else None
            ub.append(d)
        rec['ub'] = ub
        rec['src'] = src; res.append(rec); continue
    sc = o.get('scale', 1.0)
    TOT = {c: sum(n for _, n in toks_of(c, o)) for c in CORP}; ptot = sum(TOT.values())
    cnt = {}
    if o['own'] == 'form':
        forms = set(o.get('forms') or [])
        for c in CORP: cnt[c] = float(sum(n for orth, n in toks_of(c, o) if orth in forms))
    elif o['own'] == 'orthrho':
        k = aslist(o['b'])[0]; wk = kset(o['wc'])
        mine_b = sum(r['pmw'] for r in rows_of(B, k))
        allr = sum(r['pmw'] for (l, f), rs in B.items() if l == k['lemma'] for r in rs if (not k.get('pos') or r['pos'].split('-')[0] in k['pos']))
        rho = RHO_W.get(o['wc'], mine_b / allr if allr > 0 else 1.0)
        # 대화·자막 자료에는 대화(CEJC)에서의 읽기 몫을 씀(글과 말에서 읽기 비율이 다른 한자: 他 た/ほか, 金 きん/かね …)
        mine_c = sum(r['pmw'] for r in rows_of(C, k))
        allc = sum(r['pmw'] for (l, f), rs in C.items() if l == k['lemma'] for r in rs if (not k.get('pos') or r['pos'].split('-')[0] in k['pos']))
        nc = allc * 2.419171                                         # CEJC에서 그 lemma가 나온 횟수
        rho_s = rho if o['wc'] in RHO_W else (mine_c * 2.419171 + 50 * rho) / (nc + 50)   # 표본이 작으면 글 쪽 몫으로 당김(가중치 50번)
        for c in CORP:
            kan = kana = 0
            for F, sub, p, orth, n in LIDX[c].get(k['lemma'], []):
                if k.get('pos') and p not in k['pos']: continue
                ko = kset(orth)
                if ko and (ko & wk): kan += n
                elif not ko and F == k['lForm']: kana += n
            rr = rho if c == 'cc100' else math.sqrt(rho * rho_s) if c == 'tatoeba' else rho_s
            cnt[c] = kan * rr + kana
        rec['notes'].append(f'읽기 몫 글 {rho:.2f}·말 {rho_s:.2f}')
    else:
        parts = {c: split_orth(c, o) for c in CORP}
        pooled = (sum(p[0] for p in parts.values()), sum(p[1] for p in parts.values()))
        for c in CORP: cnt[c] = own_count(c, o, pooled)
    # 다른 카드 안에 든 횟수 빼기
    negs = []
    for pid in ([] if o.get('noneg') else NEGMAP.get(o['id'], [])):
        p = PAT.get(str(pid))
        if p and any(key_match(t, o) for a in p['alts'] for t in a): negs.append(pid)
    before = sum(cnt.values())
    if negs:
        for c in CORP:
            sub = sum(CNT[c]['ph'].get(pid, 0) for pid in negs)
            cnt[c] = max(0.0, cnt[c] - sub)
        rec['notes'].append('뺌:' + '·'.join(str(PAT[str(p)]['w']) for p in negs))
    after = sum(cnt.values())
    # 목록(BCCWJ·CEJC) 쪽 배율: 목록은 lemma 단위라 (내 몫 ÷ lemma 전체)를 곱함 — 글 목록은 글 말뭉치, 대화 목록은 대화 말뭉치의 몫으로
    def share(cs):
        a = sum(cnt[c] for c in cs); t = sum(TOT[c] for c in cs)
        return (a / t) if t >= 20 else None
    allsh = (after / ptot) if ptot >= 20 else ((after / before) if before > 0 else 1.0)
    if o['own'] == 'orthrho':
        mw = ms = (after / before) if before > 0 else 1.0
        use_all = o['wc'] in RHO_W
    elif o['own'] == 'form' and o.get('bscale') != 'form':
        mw = ms = 1.0; use_all = False
    else:
        mw = share(['cc100', 'tatoeba']); ms = share(['nucc', 'rpc', 'bsd', 'jdd', 'jmw'])
        if ms is None: ms = share(['nucc', 'rpc', 'bsd', 'jdd', 'jmw', 'jesc', 'opensub'])
        mw = min(1.0, allsh if mw is None else mw); ms = min(1.0, allsh if ms is None else ms); use_all = False
    if mw < 0.98 or ms < 0.98: rec['notes'].append(f'목록 배율 글 {mw:.2f}·말 {ms:.2f}')
    for c in CORP:
        cnt[c] *= sc; src[c] = cnt[c] / CNT[c]['N'] * 1e6
    rec['cnt'] = {c: round(v, 1) for c, v in cnt.items()}
    for name, idx, regs in (('B', B, BREG), ('C', C, CSIT)):
        if use_all:
            k = aslist(o['b'])[0]
            rows = [r for (l, f), rs in idx.items() if l == k['lemma'] for r in rs if (not k.get('pos') or r['pos'].split('-')[0] in k['pos'])]
            m2 = RHO_W[o['wc']] * (mw if name == 'B' else ms)
        else:
            rows = [r for k in aslist(o['b']) for r in rows_of(idx, k)]; m2 = (mw if name == 'B' else ms)
        if name == 'B':
            for g in regs: src[g] = sum(r[g] for r in rows) * m2 * sc
            src['BCCWJ'] = sum(r['pmw'] for r in rows) * m2 * sc
            if not rows: rec['notes'].append('BCCWJ 줄 없음')
        else:
            src['CEJC'] = sum(r['pmw'] for r in rows) * m2 * sc; rec['cejc_rows'] = len(rows)
    rec['src'] = src; res.append(rec)
json.dump({'N': {c: CNT[c]['N'] for c in CORP}, 'rows': res}, open(WK + '/freq_table.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('rows', len(res))
for r in res:
    if any(n.startswith(('뺌', '목록 배율')) for n in r['notes']) and (len(sys.argv) > 1) and r['w'] in sys.argv[1]: print(r['w'], r['r'], f"N{r['jl']}·{r['jn']}", r['notes'], 'B', round(r['src'].get('BCCWJ', 0), 1))
