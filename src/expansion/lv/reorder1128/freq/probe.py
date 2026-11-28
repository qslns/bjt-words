import json, sys, math
mode=sys.argv[1]; words=sys.argv[2:]
S=json.load(open(f'scores_{mode}.json'))['rows']
rk={}
for L in (3,2):
    rs=sorted([r for r in S if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
    for i,r in enumerate(rs): rk[r['id']]=i+1
print(f"{'w':<8} {'lv':>2} {'rk':>5} {'old':>5} {'F':>7} | {'S':>6} {'T':>6} {'W':>6} | {'conv':>6} {'subs':>6} {'dlg':>6} | {'web':>6} {'books':>6} {'mag':>6} {'news':>6} {'gov':>6}")
for w in words:
  for r in S:
    if r['w']==w:
        g=r['g']; Sv=r.get('S', g.get('S',0)); Wv=r.get('W', g.get('W',0))
        print(f"{r['w']:<8} N{r['jl']} {rk[r['id']]:>5} {r['jn']:>5} {r['F']:>7.1f} | {Sv:>6.1f} {g['tat']:>6.1f} {Wv:>6.1f} | {g['conv']:>6.1f} {g['subs']:>6.1f} {g['dlg']:>6.1f} | {g['web']:>6.1f} {g['books']:>6.1f} {g['mag']:>6.1f} {g['news']:>6.1f} {g['gov']:>6.1f}  {','.join(r['imp'])} {' '.join(r['notes'])[:60]}")
