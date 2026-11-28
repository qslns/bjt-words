import json, sys
name=sys.argv[1]
T={t['id']:t for t in json.load(open('/home/claude/work/freq/work/targets.json'))}
FT={r['id']:r for r in json.load(open('/home/claude/work/freq/work/freq_table.json'))['rows']}
S=json.load(open(f'/home/claude/work/freq/work/scores_{name}.json'))['rows']
rk={}
for L in (3,2):
    rs=sorted([r for r in S if r['jl']==L], key=lambda r:(-r['score'], r['jn']))
    for i,r in enumerate(rs): rk[r['id']]=i+1
for w in sys.argv[2:]:
    for r in S:
        if r['w']==w or str(r['id'])==w:
            t=T[r['id']]; g=r['g']; ft=FT[r['id']]
            print(f"N{r['jl']}·{rk[r['id']]} (옛 {r['jn']}) id{r['id']} {r['w']}({r['r']}) [{r['m'][:24]}] F{r['F']} kind={t['kind']} how={t.get('how')} own={t.get('own')} b={json.dumps(t.get('b'),ensure_ascii=False)} forms={t.get('forms')}")
            print(f"     conv {g['conv']:.1f} subs {g['subs']:.1f} dlg {g['dlg']:.1f} tat {g['tat']:.1f} web {g['web']:.1f} books {g['books']:.1f} mag {g['mag']:.1f} news {g['news']:.1f} gov {g['gov']:.1f} | cnt {ft.get('cnt')} | {r['notes']}")
