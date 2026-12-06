#!/usr/bin/env python3
"""주석서 풀이 통합 자료 — DPR + CST 굵은 글씨(DPD 사전) + 자체 추출 → glosses/ , 사이트용 data/bold/·data/ti-own/

자료 구분(2026-11-30 사용자 결정):
  - DPD 「CST Bold Definitions」 사전(data/dpd-bold/dpd-bold.json.gz, tools/dpd_bold_parse.py·dpd_bold_locate.py)에 있는 것 → 「CST 굵은 글씨」
  - DPR 주석서·복주석서 용어 찾기 목록(data/atf, tools/atf_build.py) → 「DPR」 (DPD에도 있으면 「DPR · CST 굵은 글씨」)
  - 둘 다에 없는 것 가운데 AI가 엄격한 기준으로 진짜 풀이라고 본 것(data/ti-own/own-final.json) → 「자체 추출」
중복: 같은 원문 단락에서 표제가 같거나(끝말 ti·nti, 끝 ṃ/n 차이는 같게 봄) 같은 자리에서 시작하는 풀이면 한 줄.
풀이 구절: 그 단락에서 표제가 나오는 곳부터 문장 끝까지(최대 420자) — 사이트 atfSeg와 같은 방법. DPD에서 단락을 못 찾은 1,726항목은 DPD의 글·위치를 그대로 씀.
실행: python3 -I tools/ti_gloss_build.py data glosses
"""
import json,gzip,base64,glob,re,sys,os,collections,unicodedata,regex
D=sys.argv[1].rstrip('/')+'/';O=sys.argv[2].rstrip('/')+'/'
def fold(t): return unicodedata.normalize('NFC',''.join(c for c in unicodedata.normalize('NFD',t) if not ('̀'<=c<='ͯ' or '​'<=c<='‍'))).lower()
def aF(t): return re.sub(r'[^a-z]','',fold(t))
def tiK(t):
    k=aF(t);k=re.sub(r'(n?ti)$','',k) if len(k)>5 else k
    return re.sub(r'[mn]$','',k)
L=lambda f:json.loads(gzip.decompress(base64.b64decode(open(f).read())))
books=json.load(open(D+'vri/vri-books.json'))['books'];meta=json.load(open(D+'vri/vri-meta.json'))
U=[]
for s in range(meta['shards']): U+=L(D+f'vri/vri-s{s}.txt')
isL=lambda ch: bool(ch) and bool(regex.match(r'[\p{L}\p{M}]',ch))
FC={}
def fmap(t):
    if t in FC: return FC[t]
    f=[];mp=[]
    for i,ch in enumerate(t):
        for c in aF(ch): f.append(c);mp.append(i)
    if len(FC)>20000: FC.clear()
    FC[t]=(''.join(f),mp);return FC[t]
def seg_of(t,term):
    f,mp=fmap(t);tf0=aF(term);best=None
    for tf in dict.fromkeys([tf0,re.sub(r'm$','n',tf0)]):
        if not tf: continue
        p=f.find(tf)
        while p>-1:
            if not (mp[p]>0 and isL(t[mp[p]-1])):
                z0=mp[p+len(tf)-1]+1;rest=t[z0:z0+6]
                sc=3 if regex.match(r"(?:n?ti|[’']+ti)(?![\p{L}\p{M}])",rest) else (2 if not isL(t[z0:z0+1]) else 1)
                if not best or sc>best[2]: best=(p,z0,sc)
                if sc==3: break
            p=f.find(tf,p+1)
        if best and best[2]==3: break
    if not best: return term,t[:420]+('…' if len(t)>420 else '')
    a=mp[best[0]];z=best[1]
    if best[2]==3: z+=regex.match(r"(?:n?ti|[’']+ti)",t[z:]).end()
    else:
        while z<len(t) and isL(t[z]): z+=1
    e=t.find('. ',z);e=len(t) if e<0 else e+1
    return t[a:z],t[a:min(e,a+420)]+('…' if e>a+420 else '')
def pg(x):
    m=re.match(r'^(\d+)\.(\d+)$',x or '')
    return f"{int(m.group(1))}권 {int(m.group(2))}쪽" if m and int(m.group(1)) else (f"{int(m.group(2))}쪽" if m else (x or ''))
# DPD 색인
DPD=json.loads(gzip.decompress(open(D+'dpd-bold/dpd-bold.json.gz','rb').read()))
DK=set()
for hw,ref,g,loc,txt in DPD:
    if g>=0: DK.add((g,tiK(hw)))
rows=[];K=set();SEEN={};stat=collections.Counter()
def add(src,hw,g,tok=None,seg=None,note='',extra=None):
    if extra is not None:  # 단락을 못 찾은 DPD 항목
        rows.append([hw,hw,extra[1][:420],src,extra[0],'','','','','','',note]);stat[src]+=1;return
    u=U[g];t=u[5]
    if tok is None: tok,seg=seg_of(t,hw)
    sk=(g,aF(seg[:80]))
    if sk in SEEN:
        stat[src+' (같은 자리라 뺌)']+=1;return
    b=books[u[0]]
    rows.append([hw,tok,seg,src,b['b'],b['cat'],b['f'],pg(u[1]),pg(u[2]),str(u[3] or ''),str(g),note])
    SEEN[sk]=len(rows)-1;stat[src]+=1
# 1) DPR
for f in sorted(glob.glob(D+'atf/atf-*.txt')):
    for hw,a,t in L(f):
        for g in a+t:
            k=(g,tiK(hw))
            if k in K: continue
            K.add(k)
            add('DPR · CST 굵은 글씨' if k in DK else 'DPR',hw,g)
# 2) CST 굵은 글씨(DPD)
for hw,ref,g,loc,txt in DPD:
    if g<0: add('CST 굵은 글씨',hw,None,note=ref,extra=(loc,txt));continue
    k=(g,tiK(hw))
    if k in K: continue
    K.add(k);add('CST 굵은 글씨',hw,g,note=ref)
# 3) 자체 추출
for r in json.load(open(D+'ti-own/own-final.json')):
    g=int(r[10]);k=(g,tiK(r[0]))
    if k in K: stat['자체 추출 (같은 표제라 뺌)']+=1;continue
    K.add(k);add('자체 추출',r[0],g,tok=r[1],seg=r[2],note=f"{r[3]} · {r[11]}")
os.makedirs(O,exist_ok=True)
for f in glob.glob(O+'ti-gloss-*.tsv'): os.remove(f)
HEAD=['표제','원문에 나온 꼴','풀이 구절','자료','책','분류','파일','미얀마 6차 결집판','VRI판','§','단락 번호','메모']
by=collections.defaultdict(list)
for r in rows: by[(aF(r[0])[:1] or '_')].append(r)
for k,R in by.items():
    R.sort(key=lambda r:(aF(r[0]),r[3],int(r[10]) if r[10] else 0))
    with open(O+f'ti-gloss-{k}.tsv','w',encoding='utf-8') as fh:
        fh.write('\t'.join(HEAD)+'\n')
        for r in R: fh.write('\t'.join(c.replace('\t',' ').replace('\n',' ') for c in r)+'\n')
src=collections.Counter(r[3] for r in rows)
json.dump({'rows':len(rows),'by_source':dict(src),'dropped':{k:v for k,v in stat.items() if '뺌' in k},
  'headwords':len({aF(r[0]) for r in rows}),'files':sorted(by)},open(O+'ti-gloss-meta.json','w'),ensure_ascii=False,indent=1)
# 사이트용: data/bold = CST 굵은 글씨(DPD, 단락 찾은 것) [[표제,[단락…]]], data/ti-own/own-<글자>.txt = 자체 추출
def site(kind,path_fmt,meta_path,srcs):
    M=collections.defaultdict(set)
    for r in rows:
        if r[3] in srcs and r[10]: M[r[0]].add(int(r[10]))
    files=collections.defaultdict(list)
    for hw,ids in M.items(): files[aF(hw)[:1] or '_'].append([hw,sorted(ids)])
    for f in glob.glob(path_fmt.format('*')): os.remove(f)
    for k,Lst in files.items():
        Lst.sort();open(path_fmt.format(k),'w').write(base64.b64encode(gzip.compress(json.dumps(Lst,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
    json.dump({'src':kind,'files':sorted(files),'terms':len(M),'locs':sum(len(v) for v in M.values())},open(meta_path,'w'),ensure_ascii=False)
site('CST Bold Definitions — Digital Pāḷi Dictionary(DPD) 사전, 이 사이트 VRI 단락에 연결',D+'bold/bold-{}.txt',D+'bold/bold-meta.json',{'CST 굵은 글씨','DPR · CST 굵은 글씨'})
site('자체 추출 — DPR·DPD에 없는 풀이 가운데 AI가 엄격한 기준으로 진짜 풀이라고 본 것',D+'ti-own/own-{}.txt',D+'ti-own/own-meta.json',{'자체 추출'})
print(len(rows),dict(src),{k:v for k,v in stat.items() if '뺌' in k})
