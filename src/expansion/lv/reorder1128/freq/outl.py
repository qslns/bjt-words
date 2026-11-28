import json, math, numpy as np, sys
name=sys.argv[1]
S=json.load(open(f'scores_{name}.json'))['rows']
rk={}
for L in (3,2):
    rs=sorted([r for r in S if r['jl']==L], key=lambda r:-r['score'])
    for i,r in enumerate(rs): rk[r['id']]=i+1
keys=['conv','subs','dlg','tat','web','books','mag','news','gov']
L=lambda v: math.log10(max(v,0.01))
full=[r for r in S if not r['imp']]
X=np.array([[L(r['g'][k]) for k in keys] for r in full])
for j,k in enumerate(keys):
    oth=[i for i in range(len(keys)) if i!=j]
    A=np.hstack([X[:,oth], np.ones((len(X),1))]); b,*_=np.linalg.lstsq(A,X[:,j],rcond=None)
    res=X[:,j]-A@b; sd=res.std()
    idx=np.argsort(-res)
    out=[]
    for i in idx[:400]:
        r=full[i]
        if rk[r['id']]<=1150 and res[i]>0.55: out.append(f"{r['w']}(N{r['jl']}·{rk[r['id']]} {r['g'][k]:.0f}↔예상{10**(X[i,j]-res[i]):.0f})")
    print(f'== {k} 만 유난히 높은 말 (sd {sd:.2f}):', ' '.join(out[:60]))
