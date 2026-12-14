#!/usr/bin/env python3
"""닛사야 텍스트 자료(data/nsy)에 새 문단(jsonl)을 덧붙인다 — 이미 있는 조각 nsy-s0…은 바꾸지 않는다.

이미 있는 조각의 순서·위치는 nsy-scan.txt(nsyu)·nsy-vri.txt·nsy-real.txt가 [조각, 순번]으로 가리키므로 그대로 두고,
새 문단은 그 뒤 조각(nsy-s<n0>…)에 넣는다. 색인(nsy-i-*)·nsy-meta.json은 전체 조각으로 다시 만든다(tools/mkshards.py와 같은 규칙).
nsy-scan.txt 의 nsyu 에 새 조각 몫을 더한다: 문단의 원전 id(u[8])가 앱 원문 책(pb)에 있고 원문 쪽(u[7])이 있으면 [pb 번호, 쪽], 아니면 0.
실행: python3 -I tools/nsy_add_shards.py <새 문단.jsonl> <data/nsy 폴더> [조각크기MB=4.0]
  (다시 돌릴 때는 먼저 data/nsy 를 덧붙이기 전 상태로 되돌린다 — 이미 덧붙인 조각이 있으면 멈춘다)
"""
import sys,json,gzip,re,unicodedata,collections,os,base64
src,D=sys.argv[1:3]; lim=float(sys.argv[3]) if len(sys.argv)>3 else 4.0
D=D.rstrip('/')+'/'
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def b64w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s)
    return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
meta=json.load(open(D+'nsy-meta.json')); n0=meta['shards']
scan=b64r(D+'nsy-scan.txt')
if len(scan['nsyu'])!=n0: sys.exit(f'nsyu {len(scan["nsyu"])} ≠ 조각 {n0} — 이미 덧붙인 상태로 보임')
old=[b64r(f'{D}nsy-s{k}.txt') for k in range(n0)]
new=[json.loads(l) for l in open(src)]
sh=[[]];size=0
for u in new:
    b=len(json.dumps(u,ensure_ascii=False).encode())
    if size+b>lim*1e6 and sh[-1]: sh.append([]);size=0
    sh[-1].append(u);size+=b
pbi={b:i for i,b in enumerate(scan['pb'])}
for j,s in enumerate(sh):
    b64w(f'{D}nsy-s{n0+j}.txt',s)
    scan['nsyu'].append([[pbi[u[8]],u[7]] if (u[8] in pbi and u[7]) else 0 for u in s])
b64w(D+'nsy-scan.txt',scan)
allsh=old+sh
idx=collections.defaultdict(set)
for k,s in enumerate(allsh):
    for u in s:
        for t in set(TOK.findall(fold(' '.join(x for x in u if isinstance(x,str))))):
            if len(t)>=2: idx[t].add(k)
for f in os.listdir(D):
    if re.fullmatch(r'nsy-i-\d+\.txt',f): os.remove(D+f)
by=collections.defaultdict(dict)
for t,ks in idx.items(): by[t[:2]][t]=sorted(ks)
pmap={}; grp=[{}]; gsz=0
for p_ in sorted(by):
    sz=len(json.dumps(by[p_],ensure_ascii=False))
    if gsz+sz>1_500_000 and grp[-1]: grp.append({}); gsz=0
    grp[-1].update(by[p_]); gsz+=sz; pmap[p_]=len(grp)-1
for g_,d in enumerate(grp): b64w(f'{D}nsy-i-{g_}.txt',d)
json.dump({'shards':len(allsh),'units':sum(map(len,allsh)),'pmap':pmap,'counts':[len(s) for s in allsh]},open(D+'nsy-meta.json','w'),ensure_ascii=False)
print('조각',n0,'→',len(allsh),'문단',meta['units'],'→',sum(map(len,allsh)),'색인 파일',len(grp),
      '쪽 연결',sum(1 for s in scan['nsyu'][n0:] for v in s if v),'/',len(new))
