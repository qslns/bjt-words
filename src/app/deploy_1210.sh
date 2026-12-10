#!/bin/bash
# 12/10 분카 칸 배포: 시험 통과한 빌드(test/ — JPT 묶음은 열쇠로 잠근 그대로 + 분카 묶음은 공개) + 앱 소스 + 분카 자료 + 새 카드 음성. 커밋·push는 따로.
# 저장소에 넣지 않는 것: JPT 묶음·카드·목록·열쇠·작업 상태(/home/claude/work/jpt), 작업 기록(STATE.md)
set -e
R=/home/claude/bjt-words; W=/home/claude/work; E=$W/expansion; B=$W/bunka
cp $W/app/test/index.html $R/index.html
cp $W/app/test/sw.js $R/sw.js
cp $W/app/app2.tpl.html $W/app/make.py $W/app/patch_1210.py $W/app/test_1210.mjs $W/app/bk_cards_test.mjs $W/app/test_1201.mjs $W/app/run_1210_all.sh $W/app/deploy_1210.sh $W/app/live_1210.mjs $W/app/test_app.mjs $W/app/test_1114.mjs $W/app/test_1129.mjs $W/app/progress_keep.mjs $R/src/app/
cp $E/tools/check_cards.py $R/src/expansion/tools/check_cards.py
mkdir -p $R/src/expansion/bunka
cp $B/bk_data.json $B/order_bk.json $B/order_bk_v1.json $B/cand.py $B/sel.json $B/make_bk_sheets.py $B/swap_1210.py $B/build_bk.py $B/assemble_bk.py $B/bk_audio_jobs.py $B/final_bk.jsonl $R/src/expansion/bunka/
# (작성·검수 지시서는 학습자 소개가 들어 있어 공개 저장소에 넣지 않음 — 작업 폴더 agents/common에만)
# 새 카드 음성: 분카 묶음에 든 카드 것만(뺀 카드 음성은 안 넣음)
python3 - <<'PY'
import json, shutil, os, glob
B = '/home/claude/work/bunka'; R = '/home/claude/bjt-words'
ids = {c['id'] for c in json.load(open(B + '/bk_data.json', encoding='utf-8'))['cards']}
n = 0
for i in sorted(ids):
    for f in [B + '/audio/out/audio/w/%d.mp3' % i] + sorted(glob.glob(B + '/audio/out/audio/s/%d-*.mp3' % i)):
        dst = R + '/audio/' + f.split('/audio/out/audio/')[1]
        shutil.copyfile(f, dst); n += 1
print('audio copied', n, 'for', len(ids), 'cards')
PY
python3 $W/app/guard_jx.py
echo copied
