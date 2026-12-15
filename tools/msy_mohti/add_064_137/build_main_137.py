"""본 사이트 data/nsy/nsy-scan.txt에 빳타나 모티 1권(msy 137) 원문 쪽 → PDF 쪽을 더한다(2026-12-15 저녁).
m2pdf_137.json = align137_dp.py 결과: NsyUni 142(같은 인쇄본 입력, 쪽 표시 = PDF 쪽)의 빠알리 낱말과
VRI 미얀마 글자판 abh03m7.mul.xml(빳타나 1권, M쪽)을 낱말 단위 동적 계획법으로 맞춰, M쪽 시작 낱말이 든 PDF 쪽.
입력본에 글이 있는 쪽(PDF 1~100·251~263·351~450·501~550)만. 다시 돌려도 같은 결과."""
import json,gzip,base64,os
H=os.path.dirname(os.path.abspath(__file__))
F=os.path.join(H,'../../../data/nsy/nsy-scan.txt')
o=json.loads(gzip.decompress(base64.b64decode(open(F).read())))
K='y:137'
o['nsy'].pop(K,None)
for i in list(o['map']): o['map'][i]=[x for x in o['map'][i] if x[0]!=K]
q={M:p for M,p,*r in json.load(open(os.path.join(H,'m2pdf_137.json'))) if p}
o['nsy'][K]=['msy_mohti_nissaya','p137','ပဋ္ဌာန်းပါဠိတော်နိသျ ပထမတွဲ (မိုးထိ)',26303683]
o['AY'][K]='모티 사야도 아신 자가라 (Ashin Jāgara) (추정 — 같은 판 다른 권 근거)'
o['PRY'][K]=[[1,632,0]]
L=o['map'].setdefault(str(o['pb'].index('mula_bi_07_01')),[])
# 이어진 묶음마다 따로(빈 M쪽은 0)
Ms=sorted(q); runs=[];s=Ms[0];p=Ms[0]
for m in Ms[1:]:
    if m-p>3: runs.append((s,p)); s=m
    p=m
runs.append((s,p))
for a,z in runs: L.append([K,a,[q.get(m,0) for m in range(a,z+1)]])
open(F,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
print(len(q),runs)
