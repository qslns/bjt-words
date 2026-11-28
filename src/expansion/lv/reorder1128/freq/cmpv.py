import json, sys
def load(n):
    S=json.load(open(f'scores_{n}.json'))['rows']; out={}
    for L in (3,2):
        rs=sorted([r for r in S if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
        out[L]={r['id']:(i+1,r) for i,r in enumerate(rs)}
    return out
a=load(sys.argv[1]); b=load(sys.argv[2]); K=int(sys.argv[3]) if len(sys.argv)>3 else 1000
for L in (3,2):
    A={i for i,(k,r) in a[L].items() if k<=K}; B={i for i,(k,r) in b[L].items() if k<=K}
    print(f'N{L} top{K}: same {len(A&B)}')
    print('  only',sys.argv[1],':',' '.join(f"{a[L][i][1]['w']}({a[L][i][0]}→{b[L][i][0]})" for i in sorted(A-B,key=lambda i:a[L][i][0])))
    print('  only',sys.argv[2],':',' '.join(f"{b[L][i][1]['w']}({a[L][i][0]}→{b[L][i][0]})" for i in sorted(B-A,key=lambda i:b[L][i][0])))
