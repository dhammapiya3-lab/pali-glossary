#!/usr/bin/env python3
"""「닛사야 다른 판 검색」 곁 사이트(claude.ai 아티팩트, 2026-12-14) 자료를 만든다.
2026-12-15: 문단 10번째 칸(있으면) = [스캔 책 키, PDF 쪽, 인쇄 쪽(모르면 0), 종류 0 이 판의 쪽 / 1 글 대조로 찾은 같은 글의 쪽, 「PDF−인쇄」 구간]
  — palimyanmarpitaka 판 이름 붙은 본 가운데 우리 스캔과 같은 인쇄본(비공개 저장소 pali-glossary-work nsy-editions/의 build_units.py가 만듦).
본 사이트가 256MB 한도에 차서 IAPT 입력본을 따로 둔다.
실행: python3 -I tools/nsy_iapt_site.py <새 문단.jsonl(tools/nsy_iapt_units.py)> <본 사이트 저장소> <출력 data 폴더>
만드는 것: n-s*.txt(문단 조각), n-i-*.txt(낱말 앞 두 글자 색인), n-meta.json, n-scan.txt(스캔 쪽 연결: pb·map·nsy·nsyu·저자), nsy-print.json(사본)
"""
import sys,json,gzip,re,unicodedata,collections,os,base64,shutil
src,R,D=sys.argv[1:4];D=D.rstrip('/')+'/';os.makedirs(D,exist_ok=True)
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def b64w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s)
    return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
U=[json.loads(l) for l in open(src)]
sh=[[]];size=0
for u in U:
    b=len(json.dumps(u,ensure_ascii=False).encode())
    if size+b>4e6 and sh[-1]: sh.append([]);size=0
    sh[-1].append(u);size+=b
scan=b64r(R+'/data/nsy/nsy-scan.txt');pbi={b:i for i,b in enumerate(scan['pb'])}
idx=collections.defaultdict(set);nsyu=[]
for k,s in enumerate(sh):
    b64w(f'{D}n-s{k}.txt',s)
    nsyu.append([[pbi[u[8]],u[7]] if (u[8] in pbi and u[7]) else 0 for u in s])
    for u in s:
        for t in set(TOK.findall(fold(' '.join(x for x in u if isinstance(x,str))))):
            if len(t)>=2: idx[t].add(k)
by=collections.defaultdict(dict)
for t,ks in idx.items(): by[t[:2]][t]=sorted(ks)
pmap={}; grp=[{}]; gsz=0
for p_ in sorted(by):
    sz=len(json.dumps(by[p_],ensure_ascii=False))
    if gsz+sz>1_500_000 and grp[-1]: grp.append({}); gsz=0
    grp[-1].update(by[p_]); gsz+=sz; pmap[p_]=len(grp)-1
for g_,d in enumerate(grp): b64w(f'{D}n-i-{g_}.txt',d)
used=sorted({v[0] for s in nsyu for v in s if v})
mp={str(i):scan['map'][str(i)] for i in used if str(i) in scan['map']}
keys={k for L in mp.values() for k,_,_ in L}|{u[9][0] for u in U if len(u)>9}
# 저자: 본 사이트 index.html 의 닛사야 목록(D.rows) 8번째 칸
h=open(R+'/index.html').read();k0=h.index('const D=');Dd,_=json.JSONDecoder().raw_decode(h[k0+8:])
cat={'빠알리 닛사야':'p','주석서 닛사야':'a','복주석서 닛사야':'t'};A={}
for r in Dd['rows']:
    if r[0] in cat and cat[r[0]]+':'+r[1] in keys: A[cat[r[0]]+':'+r[1]]=r[7]
b64w(D+'n-scan.txt',{'pb':scan['pb'],'map':mp,'nsy':{k:v for k,v in scan['nsy'].items() if k in keys},'nsyu':nsyu,'A':A})
shutil.copy(R+'/data/nsy/nsy-print.json',D+'nsy-print.json')
json.dump({'shards':len(sh),'units':len(U),'pmap':pmap,'counts':[len(s) for s in sh],'books':dict(collections.Counter(u[1] for u in U))},open(D+'n-meta.json','w'),ensure_ascii=False)
print('조각',len(sh),'문단',len(U),'색인',len(grp),'pb',len(mp),'스캔',len(keys),'저자',len(A))
