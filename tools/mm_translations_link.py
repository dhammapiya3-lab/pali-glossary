import json,gzip,base64,pickle,collections,re,os
def r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def w(p,o): open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
S=pickle.load(open('/tmp/S.pkl','rb')); P=pickle.load(open('pages.pkl','rb'))
MAPF={'08_visuddhimagga_01':'annya_bi_01','08_visuddhimagga_02':'annya_bi_01','08_visuddhimagga_03':'annya_bi_02','08_visuddhimagga_04':'annya_bi_02','08_dhammapada_01':'attha_ku_02_01','08_dhammapada_02':'attha_ku_02_02'}
for i in range(1,8): MAPF[f'08_jataka_0{i}']=f'attha_ku_zat_0{i}'
# 1) 곁 사이트 닛사야 문단 (원전 id, 쪽) 색인
idx=collections.defaultdict(list)
for k in range(114):
    for i,u in enumerate(S[k]):
        if u[8] and u[7]: idx[(u[8],u[7])].append([k,i])
# 2) 번역 문단에 쪽·원전·같은 쪽 닛사야
st=collections.Counter(); prev={}
for k in range(114,len(S)):
    for i,u in enumerate(S[k]):
        fid=u[1].split()[-1]; pb=MAPF.get(fid)
        if not pb: continue
        if (k,i) in P: pg=P[(k,i)][1]; prev[fid]=pg; st['쪽 찾음']+=1
        elif fid in prev: pg=prev[fid]; st['앞 문단 쪽']+=1
        else: st['쪽 없음']+=1; continue
        u[7]=pg; u[8]=pb
        while len(u)<11: u.append(0)
        refs=idx.get((pb,pg),[])
        u[10]=refs[:40] if refs else 0
        if refs: st['같은 쪽 닛사야 있음']+=1
print(st)
# 3) n-scan
side=r('/tmp/full/data/n-scan.txt'); main=r('/home/claude/pali-glossary/data/nsy/nsy-scan.txt')
assert side['pb']==main['pb']
pbi={b:i for i,b in enumerate(side['pb'])}
nsyu=side['nsyu']; print('nsyu len',len(nsyu))
while len(nsyu)<114: nsyu.append([])
nsyu=nsyu[:114]
for k in range(114,len(S)):
    nsyu.append([[pbi[u[8]],u[7]] if (len(u)>8 and u[8] in pbi and u[7]) else 0 for u in S[k]])
used={v[0] for s in nsyu[114:] for v in s if v}
added=0
for i in used:
    if str(i) not in side['map'] and str(i) in main['map']: side['map'][str(i)]=main['map'][str(i)]; added+=1
keys={kk for L in side['map'].values() for kk,_,_ in L}
for kk in keys:
    if kk not in side['nsy'] and kk in main['nsy']: side['nsy'][kk]=main['nsy'][kk]
h=open('/home/claude/pali-glossary/index.html').read();k0=h.index('const D=');Dd,_=json.JSONDecoder().raw_decode(h[k0+8:])
cat={'빠알리 닛사야':'p','주석서 닛사야':'a','복주석서 닛사야':'t'}
for row in Dd['rows']:
    if row[0] in cat:
        kk=cat[row[0]]+':'+row[1]
        if kk in keys and kk not in side['A']: side['A'][kk]=row[7]
side['nsyu']=nsyu
os.makedirs('out',exist_ok=True)
w('out/n-scan.txt',side)
for k in range(114,len(S)): w(f'out/n-s{k}.txt',S[k])
print('map 더함',added,'스캔 책',len(side['nsy']),'pbi 쓰임',sorted(side['pb'][i] for i in used))
