#!/usr/bin/env python3
"""DPD CST Bold Definitions 항목 → 이 사이트 VRI 단락(gid). 실행: python3 -I tools/dpd_bold_locate.py data <dpd.json(tools/dpd_bold_parse.py 결과)> <결과 loc.json>
문헌 약호(APt 등)마다 표본 200개로 우리 책 파일을 정한 뒤, 그 책들의 낱말 첫머리 22글자와 대조."""
# DPD 항목 → 우리 VRI 단락(gid)
import json,gzip,base64,re,unicodedata,collections,random,sys
import sys; D=sys.argv[1].rstrip('/')+'/'
def fold(t): return re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c)))
L=lambda f:json.loads(gzip.decompress(base64.b64decode(open(f).read())))
books=json.load(open(D+'vri/vri-books.json'))['books'];meta=json.load(open(D+'vri/vri-meta.json'))
U=[]
for s in range(meta['shards']): U+=L(D+f'vri/vri-s{s}.txt')
byb=collections.defaultdict(list)
for g,u in enumerate(U): byb[u[0]].append(g)
BIG={b:'|'.join(fold(U[g][5]) for g in gs) for b,gs in byb.items()}
R=json.load(open(sys.argv[2]))
K=22
def key(x): return fold(x['text'][x['start']:])[:K]
byref=collections.defaultdict(list)
for i,x in enumerate(R): byref[x['ref']].append(i)
refbooks={}
for ref,ids in byref.items():
    random.seed(1);samp=random.sample(ids,min(200,len(ids)))
    c=collections.Counter()
    for i in samp:
        k=key(R[i])
        if len(k)<K: continue
        for b,s in BIG.items():
            if k in s: c[b]+=1
    tot=len(samp)
    refbooks[ref]=[b for b,n in c.items() if n>=2 and n>=tot*0.02]
print('refs',len(byref),'with books',sum(1 for v in refbooks.values() if v))
print({r:[books[b]['f'] for b in v] for r,v in list(refbooks.items())[:12]})
# 책마다 낱말 첫머리 22글자 → gid
loc={};miss=0
for ref,ids in byref.items():
    bs=refbooks[ref]
    if not bs: miss+=len(ids);continue
    H={}
    for b in bs:
        for g in byb[b]:
            f=fold(U[g][5]);t=U[g][5]
            # 낱말 첫머리마다
            pos=0
            for m in re.finditer(r'[^\W\d_]+',t):
                k=fold(t[m.start():m.start()+60])[:K]
                if len(k)==K: H.setdefault(k,g)
    for i in ids:
        k=key(R[i])
        if len(k)<K:
            # 짧은 글: 표제+뒤 전체로
            k=fold(R[i]['text'][R[i]['start']:])
        g=H.get(k)
        if g is None:
            # 앞 글로 다시
            k2=fold(R[i]['text'])[:K]
            g=H.get(k2)
        if g is None: miss+=1;continue
        loc[i]=g
json.dump(loc,open(sys.argv[3],'w'))
print('located',len(loc),'of',len(R),'missing',miss)
