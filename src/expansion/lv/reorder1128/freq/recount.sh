#!/bin/bash
cd /home/claude/work/freq/work
export CNT_OUT=/home/claude/work/freq/work/cnt2
rm -f cnt2/done.flag
for c in nucc bsd jdd jmw tatoeba rpc jesc opensub cc100; do python3 count_pass.py $c 2 >> cnt2/recount.log 2>&1; done
echo done > cnt2/done.flag
