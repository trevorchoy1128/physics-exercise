#!/bin/bash
# 用法：tools/update_ch.sh <章>  —— 轉換 gen/<章>，打包，更新 site/data 及 index.json
set -e
cd /home/claude/exsite
CH=$1
SRC=$(python3 -c "
import glob,sys
c='$CH'
g=sorted(glob.glob('/home/claude/work/src/歷屆試題針對性練習/Book */'+c+'-*/'))
print(g[0] if g else '')")
python3 tools/conv_gen.py $CH build/fig build/gen_$CH.json --srcdir "$SRC" | tail -1
rm -rf /tmp/b_$CH && python3 tools/bundle.py build /tmp/b_$CH $CH | tail -1
cp /tmp/b_$CH/data/$CH.gz.txt site/data/
python3 - <<PY
import json
I=json.load(open('site/data/index.json')); n=json.load(open('/tmp/b_$CH/data/index.json'))['chapters'][0]
I['chapters']=[n if c['ch']=='$CH' else c for c in I['chapters']]
json.dump(I,open('site/data/index.json','w'),ensure_ascii=False)
print('total', sum(c['n'] for c in I['chapters']))
PY
