# 46권 문단을 곁 사이트에 더함: 같은 쪽 닛사야 이음(u[10]), 새 조각 n-s132~, 새 색인(앞 두 글자 묶음별 여러 파일), n-scan nsyu, n-meta
import json,gzip,base64,re,unicodedata,collections,sys,os
D=sys.argv[1]; TR=sys.argv[2]
def r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s)
    return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
meta=json.load(open(D+'n-meta.json')); base=meta['shards']
# 1) 닛사야 문단 (빠알리 책, 쪽) 색인 — 번역본(mmtr)·위키·기계판독 아닌 기존 조각 전부
idx=collections.defaultdict(list)
for k in range(base):
    for i,u in enumerate(r(f'{D}n-s{k}.txt')):
        if len(u)>8 and u[5]!='mmtr' and u[8] and u[7] and isinstance(u[7],int): idx[(u[8],u[7])].append([k,i])
U=[json.loads(l) for l in open(TR)]
st=collections.Counter()
for u in U:
    while len(u)<11: u.append(0)
    refs=idx.get((u[8],u[7]),[]) if u[8] else []
    u[10]=refs[:40] if refs else 0
    st['같은 쪽 닛사야 있음' if refs else '없음']+=1
print(st)
# 2) 조각
sh=[[]];size=0
for u in U:
    b=len(json.dumps(u,ensure_ascii=False).encode())
    if size+b>4e6 and sh[-1]: sh.append([]);size=0
    sh[-1].append(u);size+=b
tok=collections.defaultdict(set)
for j,s in enumerate(sh):
    k=base+j; w(f'{D}n-s{k}.txt',s)
    for u in s:
        for t in set(TOK.findall(fold(' '.join(x for x in u[:7] if isinstance(x,str))))):
            if len(t)>=2: tok[t].add(k)
# 3) 색인: 앞 두 글자로 묶어 파일당 약 1.2MB(JSON)
byp=collections.defaultdict(dict)
for t,v in tok.items(): byp[t[:2]][t]=sorted(v)
gi=max(max(meta['pmap'].values()),max(x for L in meta['pmap2'].values() for x in L))+1
files=[];cur={};cs=0;cp=[]
for p in sorted(byp):
    b=len(json.dumps(byp[p],ensure_ascii=False).encode())
    if cs+b>1.2e6 and cur: files.append((cur,cp));cur={};cs=0;cp=[]
    cur.update(byp[p]);cs+=b;cp.append(p)
if cur: files.append((cur,cp))
p2=meta['pmap2']
for n,(o,ps) in enumerate(files):
    w(f'{D}n-i-{gi+n}.txt',o)
    for p in ps: p2.setdefault(p,[]).append(gi+n)
meta['pmap2']=dict(sorted(p2.items()))
meta['shards']+=len(sh); meta['units']+=len(U); meta['counts']+=[len(s) for s in sh]
for kk,c in collections.Counter(u[1] for u in U).items(): meta['books'][kk]=c
meta['trShards']=sorted(set(meta.get('trShards',[]))|set(range(114,129))|set(range(base,base+len(sh))))
json.dump(meta,open(D+'n-meta.json','w'),ensure_ascii=False)
# 4) n-scan nsyu
sc=r(D+'n-scan.txt'); pbi={b:i for i,b in enumerate(sc['pb'])}
while len(sc['nsyu'])<base: sc['nsyu'].append([])
for s in sh: sc['nsyu'].append([[pbi[u[8]],u[7]] if (u[8] in pbi and u[7]) else 0 for u in s])
w(D+'n-scan.txt',sc)
print('새 조각',base,'~',base+len(sh)-1,'색인',gi,'~',gi+len(files)-1,'낱말',len(tok),'문단 합',meta['units'])
miss=sorted({u[8] for u in U if u[8] and u[8] not in pbi}); print('스캔 대응표 없는 빠알리 책',miss)
