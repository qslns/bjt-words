#!/usr/bin/env python3
"""12/10 분카 새 카드 음성 작업: jx_audio_jobs 규칙 + 음성 엔진이 전문어를 잘못 읽지 않게
 - 단어: 가타카나어가 아니면 읽기(r, 가나)로 읽힘(は로 시작하면 가타카나 — 기존 규칙)
 - 예문: 표제({} 안)와 분카 새 카드 표제가 들어간 루비 토막은 가나로. 나머지는 jx_audio_jobs.sent_text 그대로
usage: bk_audio_jobs.py CARDS.jsonl --out jobs.json"""
import sys, json, re, argparse
sys.path.insert(0, '/home/claude/work/jpt/cards'); sys.path.insert(0, '/home/claude/work/expansion/tools')
import jx_audio_jobs as J
from cardlib import ruby_segments, kata
ap = argparse.ArgumentParser(); ap.add_argument('files', nargs='+'); ap.add_argument('--out', required=True); a = ap.parse_args()
cards = [json.loads(l) for f in a.files for l in open(f, encoding='utf-8') if l.strip()]
HEADS = sorted({c['w'] for c in cards if re.search(r'[一-龥々]', c['w'])}, key=len, reverse=True)
def brace_span(j):
    """j에서 {} 안 글자의 plain 위치 [a, z)"""
    plain_pos, a, z, i = 0, None, None, 0
    while i < len(j):
        ch = j[i]
        if ch == '{': a = plain_pos; i += 1; continue
        if ch == '}': z = plain_pos; i += 1; continue
        if ch == '[':
            k = j.index('|', i); e = j.index(']', k); plain_pos += k - i - 1; i = e + 1; continue
        plain_pos += 1; i += 1
    return a, z
def kana_sent(c, j):
    segs, plain = ruby_segments(j)
    a, z = brace_span(j)
    risky = set()
    for h in HEADS:
        for m in re.finditer(re.escape(h), plain): risky.add((m.start(), m.end()))
    def hit(g):
        if a is not None and g[2] >= a and g[3] <= z: return True
        return any(g[2] >= s and g[3] <= e for s, e in risky)
    bad = [g for g in segs if hit(g)]
    if not bad: return None
    out, p = '', 0
    for g in sorted(segs, key=lambda g: g[2]):
        out += plain[p:g[2]]
        out += (kata(g[1]) if g[1].startswith('は') and g[2] == 0 else g[1]) if g in bad else g[0]
        p = g[3]
    return out + plain[p:]
jobs, tt, flag = [], {}, []
for c in cards:
    w, r = c['w'], c['r']
    wt = w if re.fullmatch(r'[ァ-ヶー・]+', w) else (kata(r) if r.startswith('は') else r)
    jobs.append({'f': 'audio/w/%d.mp3' % c['id'], 'v': J.N, 't': wt})
    for n, e in enumerate(c['e']):
        t0, _ = J.sent_text(c, n, e['j'], flag)
        t1 = kana_sent(c, e['j'])
        t = t1 if t1 is not None else t0
        tt['%d-%d' % (c['id'], n)] = t
        jobs.append({'f': 'audio/s/%d-%d.mp3' % (c['id'], n), 'v': J.K if n == 1 else J.N, 't': t})
json.dump(jobs, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
json.dump(tt, open(a.out.replace('.json', '_tt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('jobs', len(jobs), 'sent kana(전문어)', sum(1 for c in cards for n, e in enumerate(c['e']) if kana_sent(c, e['j'])))
