import json, sys
name=sys.argv[1]; L=int(sys.argv[2]); a=int(sys.argv[3]); b=int(sys.argv[4])
S=json.load(open(f'/home/claude/work/freq/work/scores_{name}.json'))['rows']
rs=sorted([r for r in S if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
print(' '.join(f"{i+1}.{r['w']}" + ('('+r['r']+')' if r['kind']!='suw' or r['affix'] or not any('一'<=c<='鿿' for c in r['w']) and any('ぁ'<=c<='ん' for c in r['w']) and r['w']!=r['r'] else '') for i,r in enumerate(rs) if a<=i+1<=b))
