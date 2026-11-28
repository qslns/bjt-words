#!/bin/bash
# 11/29 N3·N2 순서 다시 매기기 + 등급 배지 배포: 시험 통과한 빌드(test/) + 자료·스크립트를 저장소에 복사 (커밋·push는 따로)
set -e
R=/home/claude/bjt-words; W=/home/claude/work; E=$W/expansion
cp $W/app/test/index.html $R/index.html
cp $W/app/test/sw.js $R/sw.js
cp $W/build/data_app.json $R/src/build/data_app.json
cp $W/app/app2.tpl.html $W/app/patch_1129.py $W/app/test_1129.mjs $W/app/run_1129_all.sh $W/app/deploy_1129.sh $W/app/shot_1129.mjs $W/app/expect_gone_1129.py $R/src/app/
cp $E/lv/lv_order.json $R/src/expansion/lv/lv_order.json
mkdir -p $R/src/expansion/lv/reorder1128
rsync -a --delete --exclude '__pycache__' --exclude 'STATE.md' $E/lv/reorder1128/ $R/src/expansion/lv/reorder1128/
echo copied
