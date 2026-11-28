import sys, re, random
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
tg=tagger()
corp=sys.argv[1]; lemma=sys.argv[2]; lform=sys.argv[3]; N=int(sys.argv[4]) if len(sys.argv)>4 else 12; maxl=int(sys.argv[5]) if len(sys.argv)>5 else 400000
hits=[]; n=0
with open(f'/home/claude/work/freq/corp/{corp}.txt', encoding='utf-8') as f:
    for line in f:
        n+=1
        if n>maxl: break
        line=line.strip()
        for w in tg(line):
            L=(w.feature.lemma or '').split('-')[0]
            if L==lemma and w.feature.lForm==lform:
                hits.append((w.surface, w.feature.pos1, line[:64])); break
        if len(hits)>=300: break
random.seed(1); random.shuffle(hits)
import collections
print(corp, lemma, lform, 'hits', len(hits), 'in', n, 'lines; surfaces', collections.Counter(s for s,_,_ in hits).most_common(8))
for s,p,l in hits[:N]: print('   ', s, p, '|', l)
