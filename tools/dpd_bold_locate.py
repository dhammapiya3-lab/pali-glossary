#!/usr/bin/env python3
"""DPD CST Bold Definitions 항목 → 이 사이트 VRI 단락(gid). 실행: python3 -I tools/dpd_bold_locate.py data <dpd.json(tools/dpd_bold_parse.py 결과)> <결과 loc.json>
DPD 위치 글의 책 이름으로 우리 책을 정한 뒤, 그 책의 낱말 첫머리 22글자와 대조(같은 글이 여러 단락에 있으면 바로 앞 항목과 가장 가까운 단락). 거기서 못 찾은 항목은 문헌 약호별 표본으로 고른 책들에서 찾는다.
결과를 tools/dpd_bold_pack.py로 data/dpd-bold/dpd-bold.json.gz로 묶는다."""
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
# DPD 위치 글(loc, 예: "khuddakanikāye, mahāniddesa-aṭṭhakathā, 1. aṭṭhakavaggo, …")에 든 책 이름으로 우리 책을 정한다.
# (같은 구절이 여러 책에 실린 경우가 많아, 글 대조만으로 책을 고르면 다른 책 단락에 붙는다 — 2026-11-30 사용자 지적 「Abbatāti」)
BN=collections.defaultdict(list)
for i,b in enumerate(books): BN[fold(b['b'])].append(i)  # 여러 권으로 나뉜 책은 이름이 같다
VV=[i for i,b in enumerate(books) if 'vinayavinicchaya' in fold(b['b'])]
byb2=collections.defaultdict(list);nob=0
for i,x in enumerate(R):
    bs=[b for f in (fold(p) for p in x['loc'].split(',')) if f in BN for b in BN[f]]
    if not bs and 'vinayavinicchay' in fold(x['loc']): bs=VV
    if not bs: nob+=1;continue
    byb2[tuple(bs)].append(i)
print('책 이름을 못 찾은 항목',nob)
loc={};miss=nob
for bs,ids in byb2.items():
    H=[]
    for b in bs:
        h=collections.defaultdict(list)
        for g in byb[b]:
            t=U[g][5]
            for m in re.finditer(r'[^\W\d_]+',t):
                k=fold(t[m.start():m.start()+60])[:K]
                if len(k)==K and (not h[k] or h[k][-1]!=g): h[k].append(g)
        H.append(h)
    last=None
    for i in ids:
        ks=[key(R[i])]
        if len(ks[0])<K: ks=[fold(R[i]['text'][R[i]['start']:])]
        ks.append(fold(R[i]['text'])[:K])
        g=None
        for h in H:
            for k in ks:
                c=h.get(k)
                if c: g=min(c,key=lambda x:abs(x-last)) if last is not None else c[0];break
            if g is not None: break
        if g is None: miss+=1;continue
        loc[i]=g;last=g
print('책 이름으로 찾음',len(loc))
# 2단계: 책 이름의 책에서 못 찾은 항목(DPD와 우리 책 나눔이 다른 경우: 앙굿따라 2·3·4집 주석서, 자따까 권 나눔 등)은
# 문헌 약호(APt 등)마다 표본 200개로 고른 책들(많이 맞은 책부터)에서 같은 방법으로 찾는다.
byref=collections.defaultdict(list)
for i,x in enumerate(R):
    if i not in loc: byref[x['ref']].append(i)
allref=collections.defaultdict(list)
for i,x in enumerate(R): allref[x['ref']].append(i)
miss=0
for ref,ids in byref.items():
    random.seed(1);pool=allref[ref];samp=random.sample(pool,min(200,len(pool)))
    c=collections.Counter()
    for i in samp:
        k=key(R[i])
        if len(k)<K: continue
        for b,sb in BIG.items():
            if k in sb: c[b]+=1
    bs=[b for b,n in c.most_common() if n>=2 and n>=len(samp)*0.02]
    H=[]
    for b in bs:
        h=collections.defaultdict(list)
        for g in byb[b]:
            t=U[g][5]
            for m in re.finditer(r'[^\W\d_]+',t):
                k=fold(t[m.start():m.start()+60])[:K]
                if len(k)==K and (not h[k] or h[k][-1]!=g): h[k].append(g)
        H.append(h)
    last=None
    for i in ids:
        ks=[key(R[i])]
        if len(ks[0])<K: ks=[fold(R[i]['text'][R[i]['start']:])]
        ks.append(fold(R[i]['text'])[:K])
        g=None
        for h in H:
            for k in ks:
                cc=h.get(k)
                if cc: g=min(cc,key=lambda x:abs(x-last)) if last is not None else cc[0];break
            if g is not None: break
        if g is None: miss+=1;continue
        loc[i]=g;last=g
json.dump(loc,open(sys.argv[3],'w'))
print('located',len(loc),'of',len(R),'missing',miss)
