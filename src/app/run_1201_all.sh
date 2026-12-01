#!/bin/bash
# 12/1 JPT 창 배포 전 전체 시험. JXP(묶음)·JXK(열쇠)·JXW(틀린 열쇠)를 바꾸면 실제 자료로도 돎.
# 쓰기: [D=자료] [JXP=…] [JXK=…] bash run_1201_all.sh  → t_1201_*.log, 끝나면 t_1201_done.flag
cd /home/claude/work/app
D=${D:-/home/claude/work/build/data_app.json}
JXP=${JXP:-/home/claude/work/jpt/fake/payload_1580.json}
JXK=${JXK:-/home/claude/work/jpt/fake/test.key}
JXW=${JXW:-/home/claude/work/jpt/fake/test_wrong.key}
rm -f t_1201_done.flag
if [ "${NOBUILD:-0}" != "1" ]; then
  JX_PAYLOAD=$JXP JX_KEY=$JXK python3 make.py $D /home/claude/work/app/test pwa https://qslns.github.io/bjt-words/ 120 > t_1201_build.log 2>&1
  python3 make.py /tmp/data_lv.json /home/claude/work/app/test_lv pwa https://qslns.github.io/bjt-words/ 120 >> t_1201_build.log 2>&1
fi
curl -s -o /dev/null http://127.0.0.1:8765/index.html || (nohup python3 -m http.server 8765 --directory /home/claude/work/app/test >/tmp/http8765.log 2>&1 &)
curl -s -o /dev/null http://127.0.0.1:8766/index.html || (nohup python3 -m http.server 8766 --directory /home/claude/work/app/test_lv >/tmp/http8766.log 2>&1 &)
sleep 1
DATA=$D timeout 900 node test_app.mjs > t_1201_app.log 2>&1; echo EXIT $? >> t_1201_app.log
DATA=$D LV_BASE=http://127.0.0.1:8766/ LV_DATA=/tmp/data_lv.json timeout 900 node test_1114.mjs > t_1201_1114.log 2>&1; echo EXIT $? >> t_1201_1114.log
DATA=$D SAME_LV=1 timeout 900 node test_1129.mjs > t_1201_1129.log 2>&1; echo EXIT $? >> t_1201_1129.log
DATA=$D PAY=$JXP KEY=$JXK WRONG=$JXW H250=${H250:-} H500=${H500:-} timeout 900 node test_1201.mjs > t_1201_1201.log 2>&1; echo EXIT $? >> t_1201_1201.log
timeout 300 node fs_test.mjs > t_1201_fs.log 2>&1; echo EXIT $? >> t_1201_fs.log
timeout 300 node swupdate_test.mjs > t_1201_sw.log 2>&1; echo EXIT $? >> t_1201_sw.log
timeout 600 node kz_audio_test.mjs > t_1201_kz.log 2>&1; echo EXIT $? >> t_1201_kz.log
timeout 600 node furi_test.mjs > t_1201_furi.log 2>&1; echo EXIT $? >> t_1201_furi.log
# 기존 장·단어 기록·약점·설정·한자 기록은 전부 그대로여야 함(없어지는 장 없음)
OLD=/home/claude/bjt-words/index.html NEW=test/index.html EXPECT_GONE="" timeout 900 node progress_keep.mjs > t_1201_pk.log 2>&1; echo EXIT $? >> t_1201_pk.log
URL=http://127.0.0.1:8765/ VPS='820x1180,1180x820' PART=wk timeout 3000 node bug_all.mjs > t_1201_bug.log 2>&1; echo EXIT $? >> t_1201_bug.log
echo ALLDONE > t_1201_done.flag
