import sys, json, re, pickle, collections
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
T = json.load(open(WK + '/targets.json', encoding='utf-8'))
S={r['id']:r for r in json.load(open(WK+'/scores_fin1.json'))['rows']}
rk={}
for L in (3,2):
    rs=sorted([r for r in S.values() if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
    for i,r in enumerate(rs): rk[r['id']]=i+1
CORP = ['nucc', 'bsd', 'jdd', 'rpc', 'jmw', 'tatoeba', 'jesc', 'opensub', 'cc100']
base = lambda L: L.split('-')[0] if L and not L.startswith('-') else L
subof = lambda L: (L.split('-', 1)[1] if '-' in L and not L.startswith('-') else '')
IDX={}
for c in CORP:
    d = pickle.load(open(f'{WK}/cnt_{c}.pkl', 'rb')); ix = collections.defaultdict(list)
    for (L, F, p, o), n in d['uni'].items(): ix[(base(L), F)].append((subof(L), p, o, n))
    IDX[c]=ix
def aslist(x): return x if isinstance(x, list) else [x]
out=[]
for o in T:
    if o['kind']!='suw' or o.get('own')!='tok' or not kset(o['wc']): continue
    forms=collections.Counter(); 
    for c in CORP:
        for k in aslist(o['t']):
            for sub,p,orth,n in IDX[c].get((k['lemma'],k['lForm']),[]):
                if k.get('pos') and p not in k['pos']: continue
                if k.get('sub') is not None and sub!=k['sub']: continue
                forms[(orth, 'S' if c not in ('cc100','tatoeba') else 'W')]+=n
    kanaS=sum(n for (orth,m),n in forms.items() if m=='S' and not kset(orth)); totS=sum(n for (orth,m),n in forms.items() if m=='S')
    kanaW=sum(n for (orth,m),n in forms.items() if m=='W' and not kset(orth)); totW=sum(n for (orth,m),n in forms.items() if m=='W')
    if totS+totW<30: continue
    ks=kanaS/totS if totS else 0; kw=kanaW/totW if totW else 0
    topk=collections.Counter()
    for (orth,m),n in forms.items():
        if not kset(orth): topk[orth]+=n
    out.append((rk[o['id']], o, ks, kw, totS, totW, topk.most_common(4)))
lim=int(sys.argv[1]) if len(sys.argv)>1 else 1200
thr=float(sys.argv[2]) if len(sys.argv)>2 else 0.3
out.sort(key=lambda x:(x[1]['jl']!=3, x[0]))
for r,o,ks,kw,ts,tw,tk in out:
    if r<=lim and (ks>=thr or kw>=thr):
        print(f"N{o['jl']}·{r:<5}{o['w']}({o['r']}) [{o['m'][:14]}] 가나비율 말 {ks:.2f}({ts}) 글 {kw:.2f}({tw}) 가나꼴 {tk}")
