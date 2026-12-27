"""곁 사이트에서 msy 015(2001년 Word 입력본 2권)를 빼고 그 자리에 우리 교정판 2권을 넣는다 (2026-12-28, 1권 add_ed.py와 같은 방법).
실행: python3 add_ed2.py <곁 사이트 data 폴더> <u_ed2.json>   — 옛 문단은 먼저 archive/에 보관할 것(README)
n-s168(1권 교정판+2권 앞부분)·n-s169(2권 뒷부분+3권 앞부분)의 2권 자리만 바꾸고, n-s168~171의 색인 n-i-69와 pmap2를 다시 만든다. 다른 조각·색인은 그대로."""
import json,gzip,base64,re,unicodedata,collections,sys
D=sys.argv[1].rstrip('/')+'/'
def b64w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub('[\u0300-\u036f\u200b-\u200d]','',s); return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
SH=range(168,172); GI=69; OLD='msy-elibrary 015'
meta=json.load(open(D+'n-meta.json')); U=json.load(open(sys.argv[2])); S={k:b64r(f'{D}n-s{k}.txt') for k in SH}
def index():
    ix=collections.defaultdict(set)
    for k in SH:
        for u in S[k]:
            for t in TOK.findall(fold(' '.join(x for x in u if isinstance(x,str)))):
                if len(t)>=2: ix[t].add(k)
    return {t:sorted(v) for t,v in ix.items()}
was=b64r(f'{D}n-i-{GI}.txt'); now=index(); assert was==now,'지금 색인을 똑같이 되만들지 못함'
keep={k:[u for u in S[k] if u[1]!=OLD] for k in SH}; gone=sum(len(S[k])-len(keep[k]) for k in SH); assert gone==meta['books'][OLD]==1090
h=sum(u[1]==OLD for u in S[168]); assert keep[170]==S[170] and keep[171]==S[171]
S[168]=keep[168]+U[:h]; S[169]=U[h:]+keep[169]
for k in (168,169): b64w(f'{D}n-s{k}.txt',S[k])
ix=index(); b64w(f'{D}n-i-{GI}.txt',ix)
p2={p:[g for g in v if g!=GI] for p,v in meta['pmap2'].items()}
for p in {t[:2] for t in ix}: p2.setdefault(p,[]).append(GI)
meta['pmap2']=dict(sorted((p,v) for p,v in p2.items() if v))
meta['books'].pop(OLD); meta['books'][U[0][1]]=len(U); meta['counts'][168:170]=[len(S[168]),len(S[169])]; meta['units']+=len(U)-gone
assert sum(meta['counts'])==meta['units']
json.dump(meta,open(D+'n-meta.json','w'),ensure_ascii=False)
print('뺀 문단',gone,'넣은 문단',len(U),'문단 합',meta['units'],'낱말',len(was),'→',len(ix))
