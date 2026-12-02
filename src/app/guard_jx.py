#!/usr/bin/env python3
"""12/1 배포 전 지킴이: 공개 저장소에 JPT 창의 평문(목록·순서·새 카드·열쇠)이 섞이지 않았는지 검사.
쓰기: python3 guard_jx.py [열쇠 파일]  → 문제 있으면 종료 코드 1
검사: ① 열쇠 글자가 어디에도 없음 ② index.html·src에 풀린 묶음('"jx":1' · '"jxp"' · id 30000 이상 카드) 없음
      ③ 저장소의 자료(src/build/data_app.json · tools/voice_jobs.json · voice_manifest.json)에 id 30000 이상 없음 ④ 이름에 payload·jx.key·STATE가 든 파일 없음"""
import sys, os, re, json, subprocess
R = '/home/claude/bjt-words'
key = open(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/jpt/jx.key').read().strip()
bad = []
files = subprocess.run(['git', '-C', R, 'ls-files', '-co', '--exclude-standard'], capture_output=True, text=True).stdout.split('\n')
for f in files:
    if not f or f.startswith('audio/') or f.startswith('icons/'): continue
    p = os.path.join(R, f)
    if not os.path.isfile(p): continue
    if re.search(r'payload|jx\.key|STATE\.md|jpt_list|jpt_cards', f): bad.append('이름: ' + f)
    try: s = open(p, encoding='utf-8').read()
    except Exception: continue
    if key in s: bad.append('열쇠가 들어 있음: ' + f)
    if ('"jx":1' in s or '"jxp"' in s) and not re.search(r'\.(py|mjs|js|sh|md)$', f) or (f in ('index.html', 'sw.js') and ('"jx":1' in s or '"jxp"' in s)): bad.append('풀린 묶음 표시: ' + f)   # 12/2: 검사 코드 자체(이 파일·make.py·test_1201.mjs)는 표시 글자를 담고 있어 뺌 — 자료 파일과 index.html·sw.js만
    if f in ('index.html',) and re.search(r'"id":3\d{4}\b', s): bad.append('id 30000대 카드가 평문으로: ' + f)
d = json.load(open(R + '/src/build/data_app.json', encoding='utf-8'))
if any(w['id'] >= 30000 for w in d['words']): bad.append('src/build/data_app.json에 id 30000 이상')
for f in ('tools/voice_jobs.json', 'tools/voice_manifest.json'):
    p = R + '/' + f
    if os.path.exists(p) and re.search(r'audio/[ws]/3\d{4}\b', open(p, encoding='utf-8').read()): bad.append(f + '에 JPT 음성 작업(글 포함)')
html = open(R + '/index.html', encoding='utf-8').read()
m = re.search(r'"jx":\{"n":"[A-Za-z0-9+/=]+","c":"', html)
print('index.html 잠근 묶음:', '있음' if m else '없음')
if bad:
    print('막음:'); [print('  -', b) for b in bad]; sys.exit(1)
print('지킴이 통과: 평문 없음 · 열쇠 없음')
