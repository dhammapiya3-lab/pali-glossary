#!/usr/bin/env python3
"""본 사이트 data/nsy/nsy-scan.txt 에 msy 모티 판 빠알리 닛사야 스캔(53권, 우리 저장소 dhammapiya3-lab/msy_mohti_nissaya)의
「원문 쪽(미얀마판 6차 결집본 M쪽) → 그 쪽 풀이가 시작하는 PDF 쪽」 대응을 덧붙인다(2026-12-15, 사용자 선택 ㉠).

- 대응 만들기: build_main.py — palimyanmarpitaka 기본본 글의 [စာမျက်နှာ-N] 자리를, msy 쪽 맞춤 표
  (pali-glossary-work nsy-msy-pages/표, 입력본 글자위치 ↔ 스캔 PDF 쪽)의 그 자리 쪽으로 바꿈.
  표가 NsyUni 글 기준인 책은 두 글을 30글자 조각(유일한 것만, 증가 수열)으로 맞춰 자리를 옮김. → mainmap.json
- 키: y:NNN (y = msy 모티), nsy[k] = ['msy_mohti_nissaya','pNNN',이름,바이트], AY[k] = 저자, PRY = 인쇄 쪽 차이.
- 다시 돌려도 같은 결과(이미 있는 y: 몫은 지우고 다시).
실행: python3 -I tools/msy_mohti/nsy_scan_msy.py tools/msy_mohti/mainmap.json tools/msy_mohti/msy_list.tsv <요약.tsv> data
"""
import json,gzip,base64,sys,re
MP,LS,SUM,D=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4].rstrip('/')+'/'
F=D+'nsy/nsy-scan.txt'
o=json.loads(gzip.decompress(base64.b64decode(open(F).read())))
for k in [k for k in o['nsy'] if k.startswith('y:')]: del o['nsy'][k]
for i in list(o['map']): o['map'][i]=[x for x in o['map'][i] if not x[0].startswith('y:')]
CONF={'014','019','031','038'}
d={}
for l in open(SUM):
    x=l.rstrip('\n').split('\t')
    if x[0].startswith('p') and x[0][1:].isdigit(): d[x[0]]=int(x[4].split()[0])
AY={};PRY={}
for l in open(LS):
    pid,size,pages,fname=l.rstrip('\n').split('\t'); n=pid[1:]; k='y:'+n
    name=re.sub(r'^\S+ - ','',fname[:-4]); name=re.sub(r'\(\s*(.*?)\s*\)',r'(\1)',re.sub(r'\s+',' ',name)).strip()
    o['nsy'][k]=['msy_mohti_nissaya',pid,name,int(size)]
    if n!='092': AY[k]='모티 사야도 아신 자가라 (Ashin Jāgara)'+('' if n in CONF else ' (추정 — 같은 판 다른 권 근거)')
    PRY[k]=[[1,int(pages),d[pid]]]
o['AY']=AY; o['PRY']=PRY
M=json.load(open(MP)); add=0
for b,books in M.items():
    if b not in o['pb']: o['pb'].append(b)
    L=o['map'].setdefault(str(o['pb'].index(b)),[])
    for bk,pp in sorted(books.items()):
        pp={int(a):v for a,v in pp.items()}; a,z=min(pp),max(pp)
        # 빈 쪽(표시가 없던 쪽)은 앞 쪽 값으로 채움 — 원문 한 쪽의 풀이가 앞 쪽에 이어지므로
        arr=[];last=0
        for x in range(a,z+1):
            last=pp.get(x,last); arr.append(last)
        L.append(['y:'+bk[1:],a,arr]); add+=1
open(F,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
print('y entries',add,'books',len(AY))
