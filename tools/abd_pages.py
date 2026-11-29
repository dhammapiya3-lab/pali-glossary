#!/usr/bin/env python3
"""삼장사전(data/abd) 표제어마다 인쇄본 쪽 이미지(권 코드·PDF 쪽)를 붙인 대응표 data/abd/abd-pages.txt 를 만든다.

준비: git clone --depth 1 https://github.com/bthar-mx/tipitaka-abhidhana.git /tmp/abh/r
실행: python3 -I tools/abd_pages.py /tmp/abh/r data
방법:
  1) bthar ocr/<권>/articles.jsonl 의 (권, PDF 쪽, 색인 쪽, 표제어)를 모은다.
  2) 우리 항목의 출처 줄에서 「스캔본 N권 (N부) M쪽」(= 색인 쪽) 또는 「(PDF M쪽)」을 읽어 같은 권·같은 쪽·같은 표제어를 찾는다.
     출처 줄이 없는 항목은 bthar에서 표제어가 한 곳에만 있을 때만 붙인다.
  3) 못 찾은 것은 권마다 가장 흔한 (PDF 쪽 − 색인 쪽) 차이로 PDF 쪽을 셈한다.
  4) {img, books, pdf_pages, pages:[조각마다 [[권 번호, PDF 쪽] | 0, …]]} 를 gzip+base64 로 쓴다.
2026-11-29 결과: 233,161항목 중 227,608항목.
화면은 https://abhidhana-img.buddha-dhamma.net/<권>/<NNNN>.webp 를 불러온다(IEBH/BTHAR 공개 이미지).
"""
import json,gzip,base64,re,glob,sys,collections
R=sys.argv[1].rstrip('/')+'/'; D=sys.argv[2].rstrip('/')+'/abd/'
m=json.load(open(D+'abd-meta.json'))
U=[]
for s in range(m['shards']): U+=json.loads(gzip.decompress(base64.b64decode(open(D+f'abd-s{s}.txt').read())))
B=[]
for f in sorted(glob.glob(R+'ocr/*/articles.jsonl')):
    for l in open(f,encoding='utf8'):
        a=json.loads(l); B.append((a['book'],a['pdf_page'],a.get('index_page'),a['headword']))
byhw=collections.defaultdict(list)
for i,b in enumerate(B): byhw[b[3]].append(i)
def book(vol,part):
    if vol=='4': return '4'+'abc'[int(part)-1] if part else None
    if vol=='14': return {'1':'14','2':'14b','3':'14c'}.get(part) if part else '14'
    return '%02d'%int(vol)
out=[None]*len(U)
for k,u in enumerate(U):
    s=u[3] or ''; c=byhw.get(u[0],[])
    bt=re.match(r'(\d+)권(?: (\d)책)? (\d+)쪽 \(PDF (\d+)쪽\)',s); sc=re.search(r'스캔본 (\d+)권(?: (\d)부)? (\d+)쪽',s)
    if bt:
        bk=book(bt.group(1),bt.group(2)); c=[i for i in c if B[i][0]==bk and B[i][1]==int(bt.group(4))]
    elif sc:
        bk=book(sc.group(1),sc.group(2)); pg=int(sc.group(3))
        c2=[i for i in c if B[i][0]==bk and B[i][2]==pg] or [i for i in c if B[i][0]==bk and abs((B[i][2] or -9)-pg)<=1]; c=c2
    elif len({(B[i][0],B[i][1]) for i in c})!=1: c=[]
    if c: out[k]=(B[c[0]][0],B[c[0]][1])
off=collections.defaultdict(collections.Counter)
for bk,pp,ip,hw in B:
    if ip is not None: off[bk][pp-ip]+=1
npg={v['id']:v['pdf_pages'] for v in json.load(open(R+'site/volumes.json'))}
for k,u in enumerate(U):
    if out[k]: continue
    sc=re.search(r'스캔본 (\d+)권(?: (\d)부)? (\d+)쪽',u[3] or '')
    if not sc: continue
    bk=book(sc.group(1),sc.group(2))
    if bk in off:
        p=int(sc.group(3))+off[bk].most_common(1)[0][0]
        if 1<=p<=npg.get(bk,99999): out[k]=(bk,p)
codes=sorted({o[0] for o in out if o})
arr=[[codes.index(o[0]),o[1]] if o else 0 for o in out]; per=[]; i=0
for n in m['counts']: per.append(arr[i:i+n]); i+=n
obj={'img':'https://abhidhana-img.buddha-dhamma.net/','books':codes,'pdf_pages':{b:npg.get(b) for b in codes},'pages':per}
open(D+'abd-pages.txt','w').write(base64.b64encode(gzip.compress(json.dumps(obj,separators=(',',':')).encode(),9)).decode())
print(sum(1 for o in out if o),'/',len(U))
