#!/usr/bin/env python3
"""주석서 풀이(…ti) 통합 자료 — DPR + CST 굵은 글씨 정의 + 검토한 자체 추출 → glosses/

입력(모두 data/ 아래, 이 저장소의 자료):
  atf/atf-*.txt   DPR 주석서·복주석서 용어 찾기 목록(tools/atf_build.py)
  bold/bold-*.txt 6차 결집본 굵은 글씨 정의(tools/bold_build.py, DPD 규칙)
  vri/            6차 결집본 원문(VRI)
  ti-own/own_reviewed.json  자체 추출 가운데 두 자료에 없는 것과 AI 검토 판정(이 도구의 두 번째 인자로 줌)
중복: 같은 원문 단락에서 표제가 같으면(끝말 ti·nti, 끝 ṃ/n 차이는 같게 봄) 또는 같은 자리에서 시작하는 풀이면 하나만 —
      DPR → CST 굵은 글씨 → 자체 추출 순으로 먼저 나온 것을 남김(사이트 화면과 같은 규칙).
풀이 구절: 그 단락에서 표제가 나오는 곳부터 문장 끝까지(최대 420자) — 사이트 index.html 의 atfSeg와 같은 방법.
실행: python3 -I tools/ti_gloss_build.py data <own_reviewed.json> glosses
결과: glosses/ti-gloss-<첫 글자>.tsv (UTF-8, 탭 구분, 첫 줄 머리글), glosses/ti-gloss-meta.json
"""
import json,gzip,base64,glob,re,sys,os,collections,unicodedata,regex
D=sys.argv[1].rstrip('/')+'/';OWN=sys.argv[2];O=sys.argv[3].rstrip('/')+'/'
def fold(t): return unicodedata.normalize('NFC',''.join(c for c in unicodedata.normalize('NFD',t) if not ('̀'<=c<='ͯ' or '​'<=c<='‍'))).lower()
def aF(t): return re.sub(r'[^a-z]','',fold(t))
def tiK(t): return re.sub(r'm$','n',aF(t))
def tiLemma(tok):
    if re.search(r"[’']ti$",tok): return [tok[:-3]]
    b,e=tok[:-3],tok[-3:]
    return {'nti':[b+'ṃ'],'āti':[b+'a',b+'ā'],'īti':[b+'i',b+'ī'],'ūti':[b+'u',b+'ū']}.get(e,[])
L=lambda f:json.loads(gzip.decompress(base64.b64decode(open(f).read())))
books=json.load(open(D+'vri/vri-books.json'))['books'];meta=json.load(open(D+'vri/vri-meta.json'))
U=[]
for s in range(meta['shards']): U+=L(D+f'vri/vri-s{s}.txt')
isL=lambda ch: bool(ch) and bool(regex.match(r'[\p{L}\p{M}]',ch))
def around(t,k,n=420): return t[:n]+('…' if len(t)>n else '')
FC={}
def fmap(t):
    if t in FC: return FC[t]
    f=[];mp=[]
    for i,ch in enumerate(t):
        for c in aF(ch): f.append(c);mp.append(i)
    if len(FC)>20000: FC.clear()
    FC[t]=(''.join(f),mp);return FC[t]
def seg_of(t,term):
    """atfSeg: 단락 t에서 표제 term이 나오는 곳부터 문장 끝까지"""
    f,mp=fmap(t)
    tf0=aF(term);best=None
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
    if not best: return term,around(t,tf0),0
    a=mp[best[0]];z=best[1]
    if best[2]==3: z+=regex.match(r"(?:n?ti|[’']+ti)",t[z:]).end()
    else:
        while z<len(t) and isL(t[z]): z+=1
    e=t.find('. ',z);e=len(t) if e<0 else e+1
    s=t[a:min(e,a+420)]+('…' if e>a+420 else '')
    return t[a:z],s,a
def pg(x):
    m=re.match(r'^(\d+)\.(\d+)$',x or '')
    return f"{int(m.group(1))}권 {int(m.group(2))}쪽" if m and int(m.group(1)) else (f"{int(m.group(2))}쪽" if m else (x or ''))
rows=[];K=set();SEEN=set();stat=collections.Counter()
def add(src,hw,g,extra='',given=None):
    u=U[g];t=u[5]
    tok,seg,a=given if given else seg_of(t,hw)  # 자체 추출은 뽑을 때 찾은 자리(토큰·구절)를 그대로 씀
    sk=(g,aF(seg[:80]))
    if sk in SEEN: stat[src+'_dup_spot']+=1;return False
    SEEN.add(sk)
    b=books[u[0]]
    rows.append([hw,tok,seg,src,b['b'],b['cat'],b['f'],pg(u[1]),pg(u[2]),str(u[3] or ''),str(g),extra])
    stat[src]+=1;return True
# 1) DPR
for f in sorted(glob.glob(D+'atf/atf-*.txt')):
    for hw,a,t in L(f):
        for g in a+t:
            K.add((g,tiK(hw)));add('DPR',hw,g)
# 2) CST 굵은 글씨
for f in sorted(glob.glob(D+'bold/bold-*.txt')):
    for hw,ids in L(f):
        lem=[tiK(x) for x in tiLemma(hw)] if regex.search(r"(nti|[āīū]ti|[’']ti)$",hw) else []
        for g in ids:
            if (g,tiK(hw)) in K or any((g,l) in K for l in lem): stat['CST_dup_key']+=1;continue
            K.add((g,tiK(hw)));[K.add((g,l)) for l in lem];add('CST 굵은 글씨',hw,g)
# 3) 자체 추출(AI 검토에서 Y만)
own=json.load(open(OWN));oc=collections.Counter()
for x in own:
    oc[x.get('v','?')]+=1
    if x.get('v')!='Y': continue
    g=x['gid']
    if (g,tiK(x['tok'])) in K or any((g,tiK(l)) in K for l in x['lemma']): stat['own_dup_key']+=1;continue
    K.add((g,tiK(x['tok'])));add('자체 추출(AI 검토)',x['lemma'][0],g,x.get('r',''),(x['tok'],x['seg'],0))
os.makedirs(O,exist_ok=True)
HEAD=['표제','원문에 나온 꼴','풀이 구절','자료','책','분류','파일','미얀마 6차 결집판','VRI판','§','단락 번호','검토 메모']
by=collections.defaultdict(list)
for r in rows: by[(aF(r[0])[:1] or '_')].append(r)
for k,R in by.items():
    R.sort(key=lambda r:(aF(r[0]),r[3]!='DPR',r[3]!='CST 굵은 글씨',int(r[10])))
    with open(O+f'ti-gloss-{k}.tsv','w',encoding='utf-8') as fh:
        fh.write('\t'.join(HEAD)+'\n')
        for r in R: fh.write('\t'.join(c.replace('\t',' ').replace('\n',' ') for c in r)+'\n')
json.dump({'rows':len(rows),'by_source':{k:v for k,v in stat.items() if '_dup' not in k},'dropped_duplicates':{k:v for k,v in stat.items() if '_dup' in k},
  'own_review':dict(oc),'headwords':len({aF(r[0]) for r in rows}),'files':sorted(by)},open(O+'ti-gloss-meta.json','w'),ensure_ascii=False,indent=1)
print(len(rows),dict(stat),dict(oc))
