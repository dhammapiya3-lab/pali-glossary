#!/usr/bin/env python3
"""닛사야 스캔본에서 원문 단락(VRI §)의 풀이가 실제로 있는 쪽을 전체 OCR 글로 찾아 data/nsy/nsy-real.txt 를 만든다 (2026-12-12).

왜: 앱 대응표(pali_nsy_page_map)의 쪽은 원문 한 쪽의 풀이가 「시작하는 근처」의 PDF 쪽이라, 실제 대목은 보통 0~3쪽(많게는 7쪽) 뒤에 있다.
    (대응표 쪽은 PDF 쪽이다 — 책에 인쇄된 쪽과 PDF 쪽의 차이(data/nsy/nsy-print.json)가 큰 책도 어긋남은 0~2쪽이라 인쇄/PDF 차이가 아님.)
입력: OCR 글 — 저장소 갈래 nsy-ocr-s01~s10 의 ocr/<저장소>/<파일>.jsonl 을 한 폴더에 모은 것(한 줄 {"p": PDF 쪽, "t": 글})
      data/nsy/nsy-scan.txt (대응표), data/vri (원문 단락)
실행: python3 -I tools/nsy_real_build.py <OCR 폴더(ocr)> data
방법: 원문 단락마다 앞 낱말 12개(4글자 조각, 책 안에서 드문 조각일수록 무게)를 대응표 쪽 −3 ~ +15 쪽의 OCR 글과 맞춰 점수를 매기고,
      닛사야 책·원문 책마다 단락 순서대로 쪽이 뒤로 가지 않게(동적 계획법) 고른다. 시작 쪽은 같은 대목이 앞 쪽에서 이미 시작하면 앞 쪽으로,
      그 쪽 줄머리에 § 번호(미얀마 숫자)가 보이면 그 쪽으로. 끝 쪽은 단락 뒤 낱말 12개로.
결과: {"책번호|§": [[닛사야 키, 시작 PDF 쪽, 끝 PDF 쪽, 판정], …]}  판정 2 = 확실(점수가 높고 다른 쪽과 뚜렷이 다름) / 1 = 대체로(가장 맞는 쪽)
      / 0 = 못 정함(앞뒤 단락으로 정한 범위 — 시작·끝 쪽이 그 범위).
"""
import json,gzip,base64,re,sys,glob,os,unicodedata,collections,math,bisect,statistics,zlib
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from my2roman import conv
O=sys.argv[1].rstrip('/')+'/'; D=sys.argv[2].rstrip('/')+'/'
REP={'pali_nissaya_new':'p','attha_nissaya_new':'a','tika_nissaya_new':'t'}
def b64(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def fold(t):
    t=unicodedata.normalize('NFD',t); return ''.join(c for c in t if not unicodedata.combining(c)).lower()
MYW=re.compile(r'[က-႟]+'); SPL=re.compile(r'[^a-z]+')
def grams(words):
    s=set()
    for w in words:
        w='_'+w+'_'
        for i in range(len(w)-3): s.add(zlib.crc32(w[i:i+4].encode()))
    return np.array(sorted(s),dtype=np.uint32)
tr=str.maketrans('၀၁၂၃၄၅၆၇၈၉','0123456789'); NUM=re.compile(r'(?m)^[\s\.\-,\'"(]*([၀-၉]{1,4})\s*[။1၊\.,]')
GR={};NUMS={}
for f in sorted(glob.glob(O+'*/*.jsonl')):
    k=REP[f.split('/')[-2]]+':'+os.path.basename(f)[:-6]; g={};n={}
    for l in open(f):
        j=json.loads(l)
        g[j['p']]=grams([w for w in (re.sub('[^a-z]','',fold(conv(x))) for x in MYW.findall(j['t'])) if len(w)>=3])
        n[j['p']]=[int(x.translate(tr)) for x in NUM.findall(j['t'])]
    GR[k]=g;NUMS[k]=n
print('ocr books',len(GR),'pages',sum(len(v) for v in GR.values()),flush=True)
BK={}
for k,d in GR.items():
    u,c=np.unique(np.concatenate(list(d.values())),return_counts=True); BK[k]=(u,c,len(d))
def idfs(k,g):
    u,c,n=BK[k]; i=np.searchsorted(u,g); i[i>=len(u)]=0
    df=np.where(u[i]==g,c[i],0); w=np.log((n+1)/(df+1)); w[df>0.3*n]=0; return w
def score(page,g,w):
    if page.size==0: return 0.0
    i=np.searchsorted(page,g); i[i>=page.size]=0; return float(w[page[i]==g].sum())
meta=json.load(open(D+'vri/vri-meta.json')); PAR=collections.OrderedDict()
for s in range(meta['shards']):
    for u in b64(D+f'vri/vri-s{s}.txt'):
        if not u[3]: continue
        key=(int(u[0]),str(u[3]))
        if key not in PAR: PAR[key]=[u[1],[]]
        elif not PAR[key][0] and u[1]: PAR[key][0]=u[1]
        L=PAR[key][1]; seen=set(L)
        for w in SPL.split(fold(u[5])):
            if len(w)>=5 and w not in seen: L.append(w); seen.add(w)
o=b64(D+'nsy/nsy-scan.txt'); G=collections.defaultdict(list)
for (bi,para),(pg,T) in PAR.items():
    m=re.match(r'(\d+)\.(\d+)',pg or '')
    if not m: continue
    d=o['vri'].get(str(bi))
    if not d or m.group(1) not in d: continue
    pbi=d[m.group(1)]; p=int(m.group(2))
    for k,a,x in o['map'].get(str(pbi),[]):
        if k not in GR or not(a<=p<a+len(x)) or not x[p-a]: continue
        np_=x[p-a]; pages=GR[k]
        gh=grams(T[:12]); wh=idfs(k,gh); hm=float(wh.sum()) or 1
        Tl=T[-12:] if len(T)>=30 else []
        if Tl: gt=grams(Tl); wt=idfs(k,gt); tm=float(wt.sum()) or 1
        hs={};ts={}
        for q in range(np_-3,np_+16):
            if q in pages:
                hs[q]=score(pages[q],gh,wh)/hm
                if Tl: ts[q]=score(pages[q],gt,wt)/tm
        G[(k,bi)].append((para,np_,hs,ts,hm))
NEG=-1e9; RES=collections.defaultdict(list); cnt=collections.Counter()
for (k,bi),L in G.items():
    dp={0:0.0}; back=[]; med=[]
    for para,np_,hs,ts,hm in L:
        v=sorted(hs.values()); md=statistics.median(v) if v else 0; med.append(md); base=max(0.12,1.8*md)
        new=dict(dp); bk={q:(q,None) for q in dp}
        items=sorted(dp.items()); qs=[q for q,_ in items]; pre=[]; mx=NEG; arg=None
        for q,val in items:
            if val>mx: mx,arg=val,q
            pre.append((mx,arg))
        for q,fr in hs.items():
            s=fr-base
            if s<=0 or hm<3: continue
            i=bisect.bisect_right(qs,q)-1
            if i<0: continue
            val=pre[i][0]+s
            if val>new.get(q,NEG): new[q]=val; bk[q]=(pre[i][1],q)
        back.append(bk); dp=new
    q=max(dp,key=dp.get); ass=[None]*len(L)
    for i in range(len(L)-1,-1,-1):
        pq,aq=back[i][q]; ass[i]=aq; q=pq
    for i,(para,np_,hs,ts,hm) in enumerate(L):
        S=ass[i]
        nxt=next((ass[j] for j in range(i+1,len(L)) if ass[j] is not None),None)
        prv=next((ass[j] for j in range(i-1,-1,-1) if ass[j] is not None),None)
        if S is not None:
            best=S; lo=max(prv if prv is not None else -1,S-3); pn=int(para) if para.isdigit() else -1
            anc=[q for q in range(lo,S+1) if pn in NUMS[k].get(q,[])]
            if anc: S=anc[-1]
            else:
                for q in range(lo,S):
                    if q in hs and hs[q]>=0.6*hs[best] and hs[q]>=max(0.12,1.8*med[i]): S=q; break
            fr=hs[best]; sec=max([v for q,v in hs.items() if q<S-1 or q>best+1]+[0]); E=best
            if ts:
                cand=[(v,q) for q,v in ts.items() if q>=best and (nxt is None or q<=nxt+1)]
                if cand:
                    v,qe=max(cand)
                    if v>=max(0.3,2*med[i]): E=max(E,qe)
            c=2 if fr>=max(0.3,3*med[i]) and fr>=1.4*sec else 1
            RES[f'{bi}|{para}'].append([k,S,E,c])
        else:
            lo=prv if prv is not None else np_; hi=nxt if nxt is not None else np_+8
            if lo>hi: lo,hi=hi,lo
            c=0; RES[f'{bi}|{para}'].append([k,lo,hi,0])
        cnt[c]+=1
open(D+'nsy/nsy-real.txt','w').write(base64.b64encode(gzip.compress(json.dumps(RES,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
print('paragraph-nissaya pairs',sum(cnt.values()),'확실',cnt[2],'대체로',cnt[1],'못 정함(범위)',cnt[0],'paragraphs',len(RES))
