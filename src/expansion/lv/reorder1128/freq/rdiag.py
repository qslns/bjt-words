import sys, json, re, pickle, collections, math
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
T = json.load(open(WK + '/targets.json', encoding='utf-8'))
S={r['id']:r for r in json.load(open(WK+'/scores_fin1.json'))['rows']}
rk={}
for L in (3,2):
    rs=sorted([r for r in S.values() if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
    for i,r in enumerate(rs): rk[r['id']]=i+1
B=load_bccwj(); C=load_cejc()
base = lambda L: L.split('-')[0] if L and not L.startswith('-') else L
def lemidx(cs):
    lx=collections.defaultdict(lambda: collections.Counter())
    for c in cs:
        d = pickle.load(open(f'{WK}/cnt_{c}.pkl', 'rb'))
        for (L, F, p, o), n in d['uni'].items(): lx[base(L)][(F,p)]+=n
    return lx
LW=lemidx(['cc100']); LS=lemidx(['jesc','opensub','rpc','nucc','bsd','jdd','jmw'])
def aslist(x): return x if isinstance(x, list) else [x]
AFX=('接尾辞','接頭辞')
lim=int(sys.argv[1]) if len(sys.argv)>1 else 1300
out=[]
for o in T:
    if o['kind']!='suw' or o.get('own')!='tok' or not kset(o['wc']) or o['affix']: continue
    k=aslist(o['b'])[0]; pos=k.get('pos') or []
    def lshare(idx):
        rows=[(f, r['pmw']) for (l,f),rs in idx.items() if l==k['lemma'] for r in rs if r['pos'].split('-')[0] not in AFX]
        tot=sum(v for _,v in rows); mine=sum(v for f,v in rows if f==k['lForm'])
        return (mine/tot if tot>0 else None), tot, sorted(rows,key=lambda x:-x[1])[:3]
    def oshare(lx):
        c=lx.get(k['lemma'],{}); tot=sum(n for (F,p),n in c.items() if p not in AFX); mine=sum(n for (F,p),n in c.items() if F==k['lForm'] and p not in AFX)
        return (mine/tot if tot>0 else None), tot
    lb,tb,rb=lshare(B); lc,tc,rc=lshare(C); ow,tw=oshare(LW); os_,ts=oshare(LS)
    if lb is None or ow is None: continue
    if lb>0.93 and ow>0.93 and (os_ is None or os_>0.9): continue
    flagW = abs(math.log((ow+0.02)/(lb+0.02)))>math.log(1.35)
    flagS = (lc is not None and tc*2.42>=30 and os_ is not None and abs(math.log((os_+0.02)/(lc+0.02)))>math.log(1.5))
    if (flagW or flagS) and rk[o['id']]<=lim:
        out.append((o['jl']!=3, rk[o['id']], f"N{o['jl']}·{rk[o['id']]:<5}{o['w']}({o['r']}) F{S[o['id']]['F']:<7} 글: 목록 {lb:.2f} 분석기 {ow:.2f}{' ◀' if flagW else ''} | 말: CEJC {('%.2f'%lc) if lc is not None else '-'}({tc*2.42:.0f}) 분석기 {('%.2f'%os_) if os_ is not None else '-'}{' ◀' if flagS else ''} | {[(k2h(f),round(v,1)) for f,v in rb]}"))
for _,_,s in sorted(out): print(s)
