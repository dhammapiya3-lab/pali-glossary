import json,gzip,base64,re,unicodedata,collections,sys
D='/home/claude/pali-glossary/nsy-iapt-site/data/'
def b64w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s)
    return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
meta=json.load(open(D+'n-meta.json'))
U=json.load(open(sys.argv[1]))
sh=[[]];size=0
for u in U:
    b=len(json.dumps(u,ensure_ascii=False).encode())
    if size+b>4e6 and sh[-1]: sh.append([]);size=0
    sh[-1].append(u);size+=b
base=meta['shards']; idx=collections.defaultdict(set)
for j,s in enumerate(sh):
    k=base+j; b64w(f'{D}n-s{k}.txt',s)
    for u in s:
        for t in set(TOK.findall(fold(' '.join(x for x in u if isinstance(x,str))))):
            if len(t)>=2: idx[t].add(k)
gi=max(max(meta['pmap'].values()),max(x for v in meta['pmap2'].values() for x in v))+1
b64w(f'{D}n-i-{gi}.txt',{t:sorted(v) for t,v in idx.items()})
p2={p:list(v) for p,v in meta['pmap2'].items()}
for p in {t[:2] for t in idx}: p2.setdefault(p,[]).append(gi)
meta['pmap2']=dict(sorted(p2.items()))
meta['shards']+=len(sh); meta['units']+=len(U); meta['counts']+=[len(s) for s in sh]
for k,c in collections.Counter(u[1] for u in U).items(): meta['books'][k]=c
json.dump(meta,open(D+'n-meta.json','w'),ensure_ascii=False)
print('새 조각',base,'~',base+len(sh)-1,'색인',gi,'낱말',len(idx),'문단 합',meta['units'])
# 스캔 목록에 청정도론 닛사야 3권
S=b64r(D+'n-scan.txt')
for k,i,nm,by in [('n:122','122','ပြည်ဆရာတော် (ပ)',17510362),('n:125','125','ပြည်ဆရာတော် (စ)',8975370),('n:126','126','ပြည်ဆရာတော် (မ)',15747729)]:
    S['nsy'][k]=['annya_nissaya',i,nm,by]; S['A'][k]='삐 사야도 (Pyi Sayadaw) — 1권 머리말 「ဤ ပြည်မူ နိဿယ」(미얀마력 1216년 완성), 표제지에는 이름 없음'
S['A']['a:146']='아신 자나까비왕사 (Ashin Janakābhivaṃsa, 아마라뿌라 마하간다용) — 책 앞 「생애 약전」(PDF 3쪽)'
b64w(D+'n-scan.txt',S)
