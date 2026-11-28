import sys, json, re, pickle, collections, math
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
T = json.load(open(WK + '/targets.json', encoding='utf-8'))
S={r['id']:r for r in json.load(open(WK+'/scores_fin1.json'))['rows']}
rk={}
for L in (3,2):
    rs=sorted([r for r in S.values() if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
    for i,r in enumerate(rs): rk[r['id']]=i+1
B=load_bccwj()
base = lambda L: L.split('-')[0] if L and not L.startswith('-') else L
d = pickle.load(open(f'{WK}/cnt_cc100.pkl', 'rb')); NCC=d['N']
ox=collections.defaultdict(lambda: collections.Counter())
for (L, F, p, o), n in d['uni'].items(): ox[(base(L),F)][p]+=n
def aslist(x): return x if isinstance(x, list) else [x]
AFX=('接尾辞','接頭辞')
out=[]
for o in T:
    if o['kind']!='suw' or o.get('how')=='manual': continue
    k=aslist(o['b'])[0]; key=(k['lemma'],k['lForm']); rows=B.get(key,[])
    lp=collections.Counter()
    for r in rows:
        if k.get('sub') is None or r['sub']==k['sub']: lp[r['pos'].split('-')[0]]+=r['pmw']
    op={p:n/NCC*1e6 for p,n in ox.get(key,{}).items()}
    inc=set(k.get('pos') or lp.keys())
    l_in=sum(v for p,v in lp.items() if p in inc); l_out=sum(v for p,v in lp.items() if p not in inc)
    o_in=sum(v for p,v in op.items() if p in inc); o_out=sum(v for p,v in op.items() if p not in inc)
    f1 = l_out >= 0.25*max(l_in,0.3) and l_out>=1.0
    f2 = (o_out >= 2.0 and o_out >= 0.5*max(o_in,0.3))
    if f1 or f2:
        out.append((o['jl']!=3, rk[o['id']], f"N{o['jl']}·{rk[o['id']]:<5}{o['w']}({o['r']}) [{o['m'][:12]}] F{S[o['id']]['F']:<6} 쓰는 품사 {sorted(inc)} | 목록 { {p:round(v,1) for p,v in lp.items()} } | cc100 { {p:round(v,1) for p,v in op.items()} } {'◀목록 밖 품사 큼' if f1 else ''}{' ◀분석기 품사 다름' if f2 else ''}"))
for _,_,s in sorted(out): print(s)
print(len(out))
