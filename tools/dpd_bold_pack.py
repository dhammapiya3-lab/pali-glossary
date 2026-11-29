#!/usr/bin/env python3
"""DPD CST Bold Definitions(tools/dpd_bold_parse.py 결과)와 단락 연결(tools/dpd_bold_locate.py 결과)을 합쳐
data/dpd-bold/dpd-bold.json.gz 를 만든다: [[표제, 출처 약호, VRI 단락 번호(못 찾으면 -1), DPD 위치 글, 단락을 못 찾은 항목만 DPD 글], …]
실행: python3 -I tools/dpd_bold_pack.py dpd.json loc.json data/dpd-bold/dpd-bold.json.gz
"""
import json,gzip,sys
R=json.load(open(sys.argv[1]));loc=json.load(open(sys.argv[2]))
out=[]
for i,x in enumerate(R):
    g=loc.get(str(i))
    out.append([x['hw'],x['ref'],int(g) if g is not None else -1,x['loc'],'' if g is not None else x['text']])
open(sys.argv[3],'wb').write(gzip.compress(json.dumps(out,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0))
print(len(out),'located',sum(1 for o in out if o[2]>=0))
