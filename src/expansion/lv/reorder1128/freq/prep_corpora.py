#!/usr/bin/env python3
"""말뭉치를 한 줄 한 문장(발화) 글로 정리 → /home/claude/work/freq/corp/*.txt"""
import json, re, glob, zipfile, io, os, unicodedata
RAW = '/home/claude/work/freq/raw'; OUT = '/home/claude/work/freq/corp'
def norm(s): return unicodedata.normalize('NFKC', s).strip()
def w(name, lines):
    n = 0
    with open(f'{OUT}/{name}.txt', 'w', encoding='utf-8') as f:
        for l in lines:
            l = norm(l)
            if l: f.write(l + '\n'); n += 1
    print(name, n, 'lines')
# 자막 1: OpenSubtitles
def opensub():
    for l in open(RAW + '/opensub_ja.txt', encoding='utf-8', errors='ignore'):
        l = re.sub(r'^[\-−–―♪\s]+', '', l.strip()); l = re.sub(r'\s*[\-−]\s*', ' ', l)
        yield l
w('opensub', opensub())
# 자막 2: JESC
def jesc():
    import pyarrow.parquet as pq
    pf = pq.ParquetFile(RAW + '/jesc.parquet')
    for b in pf.iter_batches(batch_size=50000, columns=['translation']):
        for d in b.column('translation').to_pylist(): yield d['ja']
w('jesc', jesc())
# Tatoeba
w('tatoeba', (l.rstrip('\n').split('\t', 2)[2] for l in open(RAW + '/jpn_sentences.tsv', encoding='utf-8') if l.count('\t') >= 2))
# 名大会話コーパス
def nucc():
    for p in sorted(glob.glob(RAW + '/nucc_x/nucc/data*.txt')):
        for l in open(p, encoding='utf-8', errors='ignore'):
            l = l.strip()
            if not l or l.startswith(('＠', '@', '％', '%')): continue
            l = re.sub(r'^[A-ZＡ-Ｚ]\d*[A-Za-z0-9０-９]*[：:]', '', l)      # 말하는 사람 표시
            l = re.sub(r'[＜<][^＞>]*[＞>]', '', l)                         # ＜笑い＞ 등
            l = re.sub(r'[（(]([^）)]*)[）)]', r' \1 ', l)                  # (맞장구) 는 글자만 남김
            l = l.replace('＊', '').replace('*', '')
            yield l
w('nucc', nucc())
# BSD 비즈니스 장면 대화
def bsd():
    for fn in ('train', 'dev', 'test'):
        for sc in json.load(open(f'{RAW}/gh/BSD/{fn}.json', encoding='utf-8')):
            for u in sc['conversation']: yield u['ja_sentence']
w('bsd', bsd())
# Japanese Daily Dialogue
def jdd():
    for p in sorted(glob.glob(RAW + '/gh/japanese-daily-dialogue/data/*.json')):
        d = json.load(open(p, encoding='utf-8'))
        for dia in (d if isinstance(d, list) else d.values()):
            us = dia.get('utterances') if isinstance(dia, dict) else dia
            for u in us or []:
                yield u.get('utterance') or u.get('text') or '' if isinstance(u, dict) else str(u)
w('jdd', jdd())
# RealPersonaChat
def rpc():
    for p in sorted(glob.glob(RAW + '/gh/real-persona-chat/real_persona_chat/dialogues/*.json')):
        d = json.load(open(p, encoding='utf-8'))
        for u in d.get('utterances', []): yield u.get('text', '')
w('rpc', rpc())
# JMultiWOZ
def jmw():
    z = zipfile.ZipFile(RAW + '/gh/jmultiwoz/dataset/JMultiWOZ_1.0.zip')
    for n in z.namelist():
        if n.endswith('dialogues.json'):
            d = json.load(io.TextIOWrapper(z.open(n), encoding='utf-8'))
            for dia in (d.values() if isinstance(d, dict) else d):
                for t in dia.get('turns', []): yield t.get('utterance', '')
w('jmw', jmw())
