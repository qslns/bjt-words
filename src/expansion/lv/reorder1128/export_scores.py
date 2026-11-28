#!/usr/bin/env python3
"""freq/work/scores_<name>.json(자료별 값 포함, 저장소에 안 올림) → lv_scores_1129.json(종합 빈도 F만: 저장소에 올리는 파생값)"""
import sys, json
name = sys.argv[1] if len(sys.argv) > 1 else 'final'
S = json.load(open(f'/home/claude/work/freq/work/scores_{name}.json', encoding='utf-8'))
rows = [{'id': r['id'], 'w': r['w'], 'r': r['r'], 'lv': r['jl'], 'F': round(r['F'], 2)} for r in S['rows']]
json.dump({'note': 'F = 0.45·말 + 0.10·예문 + 0.45·글 (100만 낱말당 번). 말 = 대화 .40·자막 .30·대화문 .30, 글 = 웹 .34·책 .36·잡지 .14·신문 .12·공문서 .04 가중 기하평균. 계산: freq/score3.py', 'P': S['P'], 'rows': rows},
          open('/home/claude/work/expansion/lv/reorder1128/lv_scores_1129.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('rows', len(rows))
