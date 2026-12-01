#!/bin/bash
# 12/1 JPT 창 배포: 시험 통과한 빌드(test/ — 실제 묶음을 실제 열쇠로 잠근 것) + 앱 소스만 저장소에 복사. 커밋·push는 따로.
# 저장소에 넣지 않는 것: JPT 묶음·카드·목록·열쇠·작업 상태(/home/claude/work/jpt), JPT 음성 작업 목록(글이 들어 있음)
set -e
R=/home/claude/bjt-words; W=/home/claude/work; E=$W/expansion
cp $W/app/test/index.html $R/index.html
cp $W/app/test/sw.js $R/sw.js
cp $W/app/app2.tpl.html $W/app/make.py $W/app/patch_1201.py $W/app/test_1201.mjs $W/app/test_app.mjs $W/app/run_1201_all.sh $W/app/deploy_1201.sh $W/app/guard_jx.py $R/src/app/
cp $E/tools/check_cards.py $R/src/expansion/tools/check_cards.py
# 새 카드 음성(파일 이름은 번호뿐): JXA=음성 폴더(w/·s/)가 있으면 복사
if [ -n "${JXA:-}" ] && [ -d "$JXA" ]; then
  for sub in w s; do [ -d "$JXA/$sub" ] && cp -n "$JXA/$sub"/*.mp3 $R/audio/$sub/ 2>/dev/null || true; done
fi
python3 $W/app/guard_jx.py
echo copied
