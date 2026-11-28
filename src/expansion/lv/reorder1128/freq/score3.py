#!/usr/bin/env python3
"""N3·N2 단어 종합 빈도 점수 (최종 계산기).
 F = 0.45·말 + 0.10·예문 + 0.45·글   (백만 낱말당 번, '내가 일본어를 접하는 상황을 섞은 100만 낱말에 몇 번 나오나')
   말 = 실제 대화(CEJC+名大) .40 · 자막(JESC·OpenSubtitles) .30 · 대화문(RealPersonaChat·BSD·JDD·JMultiWOZ) .30 의 가중 기하평균
   글 = 웹(BCCWJ 知恵袋·블로그, CC-100) .34 · 책 .36 · 잡지 .14 · 신문 .12 · 공문서 .04 의 가중 기하평균
   예문 = Tatoeba
 한 자료에서만 유난히 튀는 값은 '같은 쪽 다른 자료로 예상한 값'의 K배(기본 4배)까지만 인정(위·아래 모두).
 usage: score3.py [params.json]  → scores_<name>.json"""
import sys, json, math, numpy as np
WK = '/home/claude/work/freq/work'
P = {'name': 'final', 'HP': {'S': 0.45, 'T': 0.10, 'W': 0.45}, 'HS': {'conv': 0.40, 'subs': 0.30, 'dlg': 0.30},
     'HW': {'web': 0.34, 'books': 0.36, 'mag': 0.14, 'news': 0.12, 'gov': 0.04}, 'K': 4.0, 'KT': 4.0, 'KWEB': 4.0, 'robust': True, 'z': 1.645, 'scope': 'all'}
if len(sys.argv) > 1: P.update(json.load(open(sys.argv[1])))
HP, HS, HW, K, KT, KWEB = P['HP'], P['HS'], P['HW'], P['K'], P['KT'], P['KWEB']
FT = json.load(open(WK + '/freq_table.json', encoding='utf-8')); N = FT['N']; R = FT['rows']
SZ = json.load(open(WK + '/bccwj_sizes.json')); NCEJC = 2419171
f = lambda c, n: (c + 0.5) / n * 1e6
gm = lambda a, b: math.sqrt(a * b)
def breg(r, regs): return f(sum(r['src'][g] * SZ[g] / 1e6 for g in regs), sum(SZ[g] for g in regs))
def own(r, cs): return f(sum(r['src'][c] * N[c] / 1e6 for c in cs), sum(N[c] for c in cs))
rows = []
for r in R:
    s = r['src']; g = {}
    hasB = 'PB' in s; hasC = 'CEJC' in s
    g['nucc'] = own(r, ['nucc']); g['jesc'] = own(r, ['jesc']); g['osub'] = own(r, ['opensub']); g['subs'] = gm(g['jesc'], g['osub'])
    g['rpc'] = own(r, ['rpc']); g['sit'] = own(r, ['bsd', 'jdd', 'jmw']); g['dlg'] = gm(g['rpc'], g['sit'])
    g['tat'] = own(r, ['tatoeba']); g['cc'] = own(r, ['cc100'])
    if hasC: g['conv'] = f(s['nucc'] * N['nucc'] / 1e6 + s['CEJC'] * NCEJC / 1e6, N['nucc'] + NCEJC)
    if hasB:
        g['oc'] = breg(r, ['OC']); g['oy'] = breg(r, ['OY']); g['ocoy'] = breg(r, ['OC', 'OY'])
        g['books'] = breg(r, ['LB', 'PB', 'OB']); g['mag'] = breg(r, ['PM']); g['news'] = breg(r, ['PN']); g['gov'] = breg(r, ['OW', 'OP', 'OM', 'OL'])
    rows.append((r, g, hasB, hasC))
# 빠진 자료(관용 표현 등) 메우기: 직접 센 자료들로 회귀
PRED = ['cc', 'tat', 'jesc', 'osub', 'rpc', 'sit', 'nucc']
full = [(r, g) for r, g, hb, hc in rows if hb and hc and r['kind'] == 'suw']
X = np.array([[math.log10(g[p]) for p in PRED] + [1.0] for r, g in full]); COEF = {}; R2 = {}
for t in ('conv', 'ocoy', 'books', 'mag', 'news', 'gov'):
    y = np.array([math.log10(g[t]) for r, g in full]); b, *_ = np.linalg.lstsq(X, y, rcond=None); COEF[t] = b
    R2[t] = round(float(1 - ((y - X @ b) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 3)
GRP = {'ocoy': ['OC', 'OY'], 'oc': ['OC'], 'oy': ['OY'], 'books': ['LB', 'PB', 'OB'], 'mag': ['PM'], 'news': ['PN'], 'gov': ['OW', 'OP', 'OM', 'OL']}
def pool(d, regs): return sum(d[g] * SZ[g] for g in regs) / sum(SZ[g] for g in regs)
EXMIN = P.get('exmin', 0.5)
for r, g, hb, hc in rows:
    x = np.array([math.log10(g[p]) for p in PRED] + [1.0]); imp = []
    if r['kind'] == 'phrase':
        # 구(句): BCCWJ·CEJC 목록에 그대로는 없음. 세 가지 근거를 묶어 자료별 값을 정함
        #  ① 구성 낱말 가운데 '거의 이 구에서만 쓰이는 낱말'(직접 센 말뭉치에서 비율 EXMIN 이상)이 있으면 그 낱말의 목록값 × 그 비율
        #  ② 없으면 직접 센 횟수로 회귀 예상
        #  ③ 긴 단위 목록값(있으면)은 아래쪽 한계, 구성 낱말 목록값 가운데 가장 작은 것은 위쪽 한계
        ub = r.get('ub', [])
        bw = max(ub, key=lambda u: (u['exW'] or 0), default=None); bs = max(ub, key=lambda u: (u['exS'] or 0), default=None)
        how = []
        # 긴 단위 목록값: 명사는 더 긴 복합어 안에 묻힌 횟수가 빠지므로 '아래쪽 한계'로만 씀. 접속사·부사 등은 그대로 믿음
        # (단, 웹·책에서 직접 센 횟수로 본 예상값의 LUWOK에도 못 미치면 목록의 단위가 다른 것으로 보고 안 믿음)
        luw_exact = False
        if hb:
            pa = math.sqrt(g['ocoy'] * g['books']); pp = math.sqrt(10 ** float(x @ COEF['ocoy']) * 10 ** float(x @ COEF['books']))
            luw_exact = ('名詞' not in r.get('luw_pos', ['名詞'])) and pa / pp >= P.get('luw_ok', 0.2)
        eW = (bw['exW'] or 0) if bw else 0
        for t, regs in GRP.items():
            if t in ('oc', 'oy'): continue
            pred = 10 ** float(x @ COEF[t]); luw = g[t] if hb else None; flo = 0.5 / sum(SZ[q] for q in regs) * 1e6
            comp = max(pool(bw, regs) * min(1.0, eW), flo) if bw else None
            if eW >= EXMIN: est = comp; how.append('독점')
            elif luw_exact: est = luw; how.append('긴 단위')
            elif eW >= 0.1: est = math.sqrt(comp * pred); how.append('몫·예상')
            else: est = pred; how.append('예상')
            if ub: est = min(est, max(min(pool(u, regs) for u in ub), flo))
            if luw is not None: est = max(est, luw)
            g[t] = est
        imp.append('bccwj:' + how[0]); hb = False
        # 대화: 名大는 직접 센 값, CEJC는 ①(말 쪽 비율) 또는 회귀 예상(위쪽 한계 안에서)
        predc = 10 ** float(x @ COEF['conv']); nuc = r['src']['nucc'] * N['nucc'] / 1e6
        if bs and (bs['exS'] or 0) >= EXMIN: cej = bs['CEJC'] * min(1.0, bs['exS']); g['conv'] = f(nuc + cej * NCEJC / 1e6, N['nucc'] + NCEJC); imp.append('conv:독점')
        else:
            cap = f(nuc + (min(u['CEJC'] for u in ub) if ub else 1e9) * NCEJC / 1e6, N['nucc'] + NCEJC); lo = f(nuc, N['nucc'] + NCEJC)
            g['conv'] = min(max(predc, lo), cap); imp.append('conv:예상')
        g['web'] = gm(g['ocoy'], g['cc'])
    else:
        if not hc: g['conv'] = 10 ** float(x @ COEF['conv']); imp.append('conv')
        if not hb:
            for t in ('ocoy', 'books', 'mag', 'news', 'gov'): g[t] = 10 ** float(x @ COEF[t])
            imp.append('bccwj'); g['web'] = gm(g['ocoy'], g['cc'])
        else:  # 웹: 知恵袋·블로그·CC-100 셋 중 가운데값의 KWEB배를 넘는(밑도는) 값은 눌러서(올려서) 씀
            m = sorted([g['oc'], g['oy'], g['cc']])[1]; cl = lambda v: min(max(v, m / KWEB), m * KWEB)
            pers = (cl(g['oc']) * SZ['OC'] + cl(g['oy']) * SZ['OY']) / (SZ['OC'] + SZ['OY']); g['web'] = gm(pers, cl(g['cc']))
    g['_imp'] = imp
# 튀는 값 누르기: 같은 쪽 다른 자료로 예상한 값의 K배까지만
COMP_S, COMP_W = list(HS), list(HW)
fullg = [g for r, g, hb, hc in rows if hb and hc]
def fit(target, preds):
    A = np.array([[math.log10(g[p]) for p in preds] + [1.0] for g in fullg]); y = np.array([math.log10(g[target]) for g in fullg])
    b, *_ = np.linalg.lstsq(A, y, rcond=None); res = y - A @ b; return b, float(res.std())
REG = {}
ALLC = COMP_S + COMP_W + ['tat']
for grp in (COMP_S, COMP_W):
    for t in grp:
        pr = [p for p in (ALLC if P['scope'] == 'all' else grp) if p != t]; REG[t] = (pr,) + fit(t, pr)
REG['tat'] = (COMP_S + COMP_W,) + fit('tat', COMP_S + COMP_W)
LK, LKT = math.log10(K), math.log10(KT); nclip = {}
out = []
for r, g, hb, hc in rows:
    h = dict(g); clipped = []
    if P['robust']:
        for t, (preds, b, sd) in REG.items():
            pred = float(np.array([math.log10(g[p]) for p in preds] + [1.0]) @ b); lk = (P['z'] * sd) if P['z'] else (LKT if t == 'tat' else LK)
            v = math.log10(g[t]); v2 = min(max(v, pred - lk), pred + lk)
            if abs(v2 - v) > 1e-9: h[t] = 10 ** v2; clipped.append(t + ('↓' if v2 < v else '↑')); nclip[t + ('↓' if v2 < v else '↑')] = nclip.get(t + ('↓' if v2 < v else '↑'), 0) + 1
    wg = lambda ws: 10 ** (sum(w * math.log10(h[k]) for k, w in ws.items()) / sum(ws.values()))
    S = wg(HS); W = wg(HW); T = h['tat']
    F = HP['S'] * S + HP['T'] * T + HP['W'] * W
    out.append({'id': r['id'], 'w': r['w'], 'r': r['r'], 'jl': r['jl'], 'jn': r['jn'], 'm': r['m'], 'kind': r['kind'], 'affix': r['affix'], 'F': round(F, 3), 'score': round(math.log10(F) + 3, 4),
                'S': round(S, 2), 'T': round(T, 2), 'W': round(W, 2), 'g': {k: round(v, 2) for k, v in g.items() if k != '_imp'}, 'h': {k: round(h[k], 2) for k in COMP_S + COMP_W + ['tat']},
                'clip': clipped, 'imp': g['_imp'], 'notes': r.get('notes', [])})
json.dump({'P': P, 'R2': R2, 'REG': {t: {'preds': v[0], 'sd': round(v[2], 3)} for t, v in REG.items()}, 'nclip': nclip, 'rows': out}, open(f"{WK}/scores_{P['name']}.json", 'w', encoding='utf-8'), ensure_ascii=False)
print(P['name'], 'rows', len(out), 'R2', R2, '\n reg sd', {t: round(v[2], 2) for t, v in REG.items()}, '\n clipped', dict(sorted(nclip.items())))
