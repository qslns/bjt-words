#!/bin/bash
# 11/29 N3·N2 순서 다시 매기기 + 등급 배지 배포 전 전체 시험
cd /home/claude/work/app
D=${D:-/home/claude/work/build/data_app.json}
rm -f t_1129_done.flag
DATA=$D timeout 900 node test_app.mjs > t_1129_app.log 2>&1; echo EXIT $? >> t_1129_app.log
DATA=$D LV_BASE=http://127.0.0.1:8766/ LV_DATA=/tmp/data_lv.json timeout 900 node test_1114.mjs > t_1129_1114.log 2>&1; echo EXIT $? >> t_1129_1114.log
DATA=$D timeout 900 node test_1129.mjs > t_1129_1129.log 2>&1; echo EXIT $? >> t_1129_1129.log
timeout 300 node fs_test.mjs > t_1129_fs.log 2>&1; echo EXIT $? >> t_1129_fs.log
timeout 300 node swupdate_test.mjs > t_1129_sw.log 2>&1; echo EXIT $? >> t_1129_sw.log
timeout 600 node kz_audio_test.mjs > t_1129_kz.log 2>&1; echo EXIT $? >> t_1129_kz.log
timeout 600 node furi_test.mjs > t_1129_furi.log 2>&1; echo EXIT $? >> t_1129_furi.log
# N3·N2 장(83개)은 순서가 바뀌어 키가 전부 새로 — 그 밖의 장·단어 기록·약점·설정·한자 기록은 그대로여야 함 (목록: python3 expect_gone_1129.py > /tmp/expect_gone.txt)
OLD=/home/claude/bjt-words/index.html NEW=test/index.html EXPECT_GONE="$(cat /tmp/expect_gone.txt)" timeout 900 node progress_keep.mjs > t_1129_pk.log 2>&1; echo EXIT $? >> t_1129_pk.log
URL=http://127.0.0.1:8765/ VPS='820x1180,1180x820' PART=wk timeout 3000 node bug_all.mjs > t_1129_bug.log 2>&1; echo EXIT $? >> t_1129_bug.log
echo ALLDONE > t_1129_done.flag
