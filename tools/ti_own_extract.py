# 자체 추출(…ti) 가운데 DPR·CST 굵은 글씨에 없는 곳을 출처와 함께 뽑는다 (사이트 index.html의 tiFind·중복 비교 규칙과 같음)
# 실행: 작업 폴더에서 python3 -I <저장소>/tools/ti_own_extract.py (D는 저장소의 data/ 경로로 맞춤). 결과 own_all.json
import json,gzip,base64,glob,re,unicodedata,collections,regex,sys
D='data/'
def fold(t): return unicodedata.normalize('NFC',''.join(c for c in unicodedata.normalize('NFD',t) if not ('̀'<=c<='ͯ' or '​'<=c<='‍'))).lower()
def aF(t): return re.sub(r'[^a-z]','',fold(t))
def tiK(t): return re.sub(r'm$','n',aF(t))
def tiLemma(tok):
    if re.search(r"[’']ti$",tok): return [tok[:-3]]
    b,e=tok[:-3],tok[-3:]
    return {'nti':[b+'ṃ'],'āti':[b+'a',b+'ā'],'īti':[b+'i',b+'ī'],'ūti':[b+'u',b+'ū']}.get(e,[])
TIRE=regex.compile(r"(?:^|[.;:!?–—)\]]\s+)(\p{Lu}[\p{L}\p{M}’'\-]*?(?:nti|[āīū]ti|[’']ti))(?=[\s,.;:!?–—]|$)")
L=lambda f:json.loads(gzip.decompress(base64.b64decode(open(f).read())))
books=json.load(open(D+'vri/vri-books.json'))['books'];meta=json.load(open(D+'vri/vri-meta.json'))
U=[]
for s in range(meta['shards']): U+=L(D+f'vri/vri-s{s}.txt')
K=set()
for f in glob.glob(D+'atf/atf-*.txt'):
    for hw,a,t in L(f):
        for g in a+t: K.add((g,tiK(hw)))
for f in glob.glob(D+'bold/bold-*.txt'):
    for hw,ids in L(f):
        lem=[tiK(x) for x in tiLemma(hw)] if regex.search(r"(nti|[āīū]ti|[’']ti)$",hw) else []
        for g in ids:
            K.add((g,tiK(hw)))
            for l in lem: K.add((g,l))
out=[];seen=set()
for g,u in enumerate(U):
    b=books[u[0]]
    if b['cat'] not in ('주석서','복주석서'): continue
    t=u[5]
    for m in TIRE.finditer(t):
        tok=m.group(1);lem=tiLemma(tok)
        if not lem: continue
        if (g,tiK(tok)) in K or any((g,tiK(l)) in K for l in lem): continue
        a=m.start(1);e=t.find('. ',a+len(tok));e=len(t) if e<0 else e+1
        seg=t[a:min(e,a+420)]+('…' if e>a+420 else '')
        sk=(g,aF(seg[:80]))
        if sk in seen: continue
        seen.add(sk)
        out.append({'gid':g,'book':b['b'],'file':b['f'],'cat':b['cat'],'M':u[1],'V':u[2],'para':u[3],'tok':tok,'lemma':lem,'seg':seg})
json.dump(out,open('own_all.json','w'),ensure_ascii=False)
print(len(out))
c=collections.Counter(aF(x['lemma'][0]) for x in out)
print(c.most_common(80))
