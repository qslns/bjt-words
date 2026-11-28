import sys, re, random
sys.path.insert(0, '/home/claude/work/freq/work')
from common import *
tg=tagger()
corp=sys.argv[1]; lemma=sys.argv[2]; lform=sys.argv[3]; surf=sys.argv[4].split(','); N=int(sys.argv[5]) if len(sys.argv)>5 else 12
pat=re.compile('|'.join(map(re.escape,surf)))
hits=[]; n=0
with open(f'/home/claude/work/freq/corp/{corp}.txt', encoding='utf-8') as f:
    for line in f:
        n+=1
        if n>3000000: break
        if not pat.search(line): continue
        line=line.strip()
        for w in tg(line):
            L=(w.feature.lemma or '').split('-')[0]
            if L==lemma and w.feature.lForm==lform and not kset(w.surface):
                hits.append((w.surface, line[:70])); break
        if len(hits)>=400: break
random.seed(1); random.shuffle(hits)
print(corp, lemma, lform, 'hits', len(hits))
for s,l in hits[:N]: print('   ', s, '|', l)
