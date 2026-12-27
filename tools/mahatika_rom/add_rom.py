"""대복주 닛사야 1~4권 문단(n-s168~171)에 로마자 칸 u[10]을 넣고 색인 n-i-69·pmap2를 다시 만든다. 여러 번 돌려도 결과가 같다.
실행: python3 add_rom.py <곁 사이트 data 폴더>   (다음 권 교정판을 넣은 뒤에도 꼭 다시 돌릴 것 — add_ed·replace_ed는 이 칸을 모름)"""
import sys,re,json,collections
from roman import *
D=sys.argv[1].rstrip('/')+'/'; SH=range(168,172); GI=69
def b64w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub('[\u0300-\u036f\u200b-\u200d]','',s); return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
meta=json.load(open(D+'n-meta.json')); S={k:b64r(f'{D}n-s{k}.txt') for k in SH}
def index():
    ix=collections.defaultdict(set)
    for k in SH:
        for u in S[k]:
            for t in TOK.findall(fold(' '.join(x for x in u if isinstance(x,str)))):
                if len(t)>=2: ix[t].add(k)
    return {t:sorted(v) for t,v in ix.items()}
was=b64r(f'{D}n-i-{GI}.txt'); assert was==index(),'지금 색인을 똑같이 되만들지 못함'
W=vri_words(); n=0
for k in SH:
    for i,u in enumerate(S[k]):
        assert len(u) in (10,11) and (u[1].startswith('우리 교정판 대복주') or u[1].startswith('msy-elibrary 01'))
        w,_=words(u,W); n+=bool(w); S[k][i]=u[:10]+[' '.join(w)]
    b64w(f'{D}n-s{k}.txt',S[k])
ix=index(); assert all(t in ix for t in was if not re.match('[a-z]',t)); b64w(f'{D}n-i-{GI}.txt',ix)
p2={p:[g for g in v if g!=GI] for p,v in meta['pmap2'].items()}
for p in {t[:2] for t in ix}: p2.setdefault(p,[]).append(GI)
meta['pmap2']=dict(sorted((p,v) for p,v in p2.items() if v)); json.dump(meta,open(D+'n-meta.json','w'),ensure_ascii=False)
print('로마자 칸이 있는 문단',n,'/',sum(map(len,S.values())),'색인 낱말',len(was),'→',len(ix))
