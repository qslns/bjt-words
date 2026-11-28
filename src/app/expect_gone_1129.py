#!/usr/bin/env python3
"""progress_keep.mjs의 EXPECT_GONE(11/29): N3·N2 장 83개 전부 — 순서가 바뀌어 장 키가 새로 생김. usage: expect_gone_1129.py > /tmp/expect_gone.txt"""
def gen(total):
    L = []; p = 0
    while p * 500 < total:
        ps = p * 500 + 1; pe = min(total, ps + 499); bs = ps
        while bs <= pe:
            be = min(pe, bs + 249); e = min(be, bs + 49)
            while True:
                L.append((bs, e, 'step'))
                if e >= be: break
                e = min(be, e + 50)
            bs += 250
        if pe - ps + 1 > 250: L.append((ps, pe, 'review'))
        p += 1
    if total > 500: L.append((1, total, 'all'))
    return L
out = []
for total in (1964, 1573):
    g = gen(total)
    if total > 1000: g.insert(len(g) - 1, (1, 1000, 'all'))
    out += [f'P:{a}-{b}:{k}' for a, b, k in g]
print(','.join(out))
