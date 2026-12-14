#!/usr/bin/env python3
"""곁 사이트 기본본(palimyanmarpitaka (= NsyUni …))의 입력 실수로 두 번 이상 실린 문단 8개를 뺀다 (2026-12-15). 조각 나누기·문단 번호는 그대로, 남기는 문단과 글자까지 같은지 확인한 뒤 뺌. 실행: 저장소 맨 위에서 python3 -I tools/nsy_iapt_dedup.py"""
D='nsy-iapt-site/data/'
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def b64w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def norm(s):
    s=re.sub('[^က-၉၌-႟]','',s); return s.replace('ါ','ာ').replace('်','').replace('္','')
# 뺄 문단: (책 id, 뺄 번호, 같은 글인 남길 번호)
RM=[('attha_ku_10',n,'1361') for n in ('1362','1363','1364')]+[('attha_ku_11','1282','1281')]+[('tika_vi_05',str(a),str(a-4)) for a in range(168,172)]
m=json.load(open(D+'n-meta.json'))
S=[b64r(f'{D}n-s{k}.txt') for k in range(m['shards'])]
loc={}
for k,s in enumerate(S):
    for j,u in enumerate(s):
        if '(= NsyUni' in u[1]: loc[(u[1].split()[2],u[2])]=(k,j)
drop=collections.defaultdict(set)
for b,n,keep in RM:
    k,j=loc[(b,n)]; k2,j2=loc[(b,keep)]
    assert norm(S[k][j][3])==norm(S[k2][j2][3]) and S[k][j][3]==S[k2][j2][3], (b,n)
    drop[k].add(j); print('뺌',b,n,'= 남김',keep,'조각',k,k2)
scan=b64r(D+'n-scan.txt')
for k,js in drop.items():
    S[k]=[u for j,u in enumerate(S[k]) if j not in js]
    scan['nsyu'][k]=[v for j,v in enumerate(scan['nsyu'][k]) if j not in js]
    b64w(f'{D}n-s{k}.txt',S[k])
b64w(D+'n-scan.txt',scan)
U=[u for s in S for u in s]
m['units']=len(U); m['counts']=[len(s) for s in S]; m['books']=dict(collections.Counter(u[1] for u in U))
json.dump(m,open(D+'n-meta.json','w'),ensure_ascii=False)
# 색인이 그대로인지 확인(같은 글이 남아 있으므로 낱말→조각은 바뀌지 않아야 함)
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s); return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
for k in drop:
    toks=set()
    for u in S[k]: toks|={t for t in TOK.findall(fold(' '.join(x for x in u if isinstance(x,str)))) if len(t)>=2}
    print('조각',k,'낱말 수',len(toks))
print('문단',len(U))
