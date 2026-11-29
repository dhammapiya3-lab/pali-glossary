#!/usr/bin/env python3
"""닛사야 스캔본(pndaza 앱 PDF)의 쪽을 원문 검색 결과에 붙이는 자료 data/nsy/nsy-scan.txt 를 만든다.

근거: pndaza/pali_nissaya_new · attha_nissaya_new · tika_nissaya_new 의 assets/database/*_nsy.db
      표 pali_nsy_page_map(6차 결집본 미얀마판 책·쪽 → 닛사야 책·PDF 쪽), nsy_books, assets/books/pdf/<id>.pdf
실행: python3 -I tools/nsy_scan_build.py /tmp/nsy data
  (/tmp/nsy 아래에 세 저장소를 clone 하고 DB를 checkout, sizes.txt = "저장소종류 파일이름 바이트" 줄들)
내용:
  pb      : 앱의 원문 책 id 목록(mula_vi_01 …)
  vri     : {우리 VRI 책 번호: {미얀마판 권 번호: pb 번호}} — 우리 원문 단락의 M쪽(권.쪽)을 앱 책·쪽으로 바꿈
  map     : pb 번호마다 [[닛사야 키, 첫 원문 쪽, [닛사야 PDF 쪽 …]], …]  (원문 쪽 순서, 없는 쪽은 0)
  nsy     : {닛사야 키: [저장소, 파일 id, 앱 이름표, 바이트]}  키 = p:10101 / a:001 / t:001
  nsyu    : 닛사야 OCR 조각마다 [[pb 번호, 원문 쪽] | 0, …] — OCR 자료의 책 약호·문단을 VRI 단락(같은 § + 글 대조)으로 이어 M쪽을 얻음
"""
import sqlite3,json,gzip,base64,re,sys,collections,unicodedata
R=sys.argv[1].rstrip('/')+'/'; D=sys.argv[2].rstrip('/')+'/'
REPO={'p':'pali_nissaya_new','a':'attha_nissaya_new','t':'tika_nissaya_new'}
DB={'p':'pali','a':'attha','t':'tika'}
size={}
for l in open(R+'sizes.txt'):
    r,f,n=l.split(); size[(r[0],f[:-4])]=int(n)
pb=[];pbi={};MAP=collections.defaultdict(lambda: collections.defaultdict(dict));NSY={}
for k,db in DB.items():
    c=sqlite3.connect(f'{R}{REPO[k]}/assets/database/{db}_nsy.db')
    for i,n,cat,pc in c.execute('select id,name,category,pagecount from nsy_books'):
        if (k,i) in size: NSY[f'{k}:{i}']=[REPO[k],i,n or '',size[(k,i)]]
    for b,p,ni,np_ in c.execute('select pali_book_id,pali_book_page_number,nsy_book_id,nsy_book_page_number from pali_nsy_page_map'):
        if not ni or not np_ or f'{k}:{ni}' not in NSY: continue
        if b not in pbi: pbi[b]=len(pb); pb.append(b)
        MAP[pbi[b]][f'{k}:{ni}'][int(p)]=int(np_)
mapo={}
for i,d in MAP.items():
    L=[]
    for key,pp in d.items():
        a,z=min(pp),max(pp); L.append([key,a,[pp.get(x,0) for x in range(a,z+1)]])
    mapo[i]=L
# 우리 VRI 책 → 앱 원문 책 (파일 이름·미얀마판 권으로)
B=json.load(open(D+'vri/vri-books.json'))['books']
RULE={'vin01m':'mula_vi_01','vin02m1':'mula_vi_02','vin02m2':'mula_vi_03','vin02m3':'mula_vi_04','vin02m4':'mula_vi_05',
 's0101m':'mula_di_01','s0102m':'mula_di_02','s0103m':'mula_di_03','s0201m':'mula_ma_01','s0202m':'mula_ma_02','s0203m':'mula_ma_03',
 's0301m':'mula_sa_01','s0302m':'mula_sa_02','s0303m':'mula_sa_03','s0304m':'mula_sa_04','s0305m':'mula_sa_05',
 's0401m':'mula_an_01','s0402m1':'mula_an_02','s0402m2':'mula_an_03','s0402m3':'mula_an_04','s0403m1':'mula_an_05','s0403m2':'mula_an_06','s0403m3':'mula_an_07',
 's0404m1':'mula_an_08','s0404m2':'mula_an_09','s0404m3':'mula_an_10','s0404m4':'mula_an_11',
 's0501m':'mula_ku_01','s0502m':'mula_ku_02','s0503m':'mula_ku_03','s0504m':'mula_ku_04','s0505m':'mula_ku_05','s0506m':'mula_ku_06','s0507m':'mula_ku_07',
 's0508m':'mula_ku_08','s0509m':'mula_ku_09','s0510m1':'mula_ku_10','s0510m2':'mula_ku_11','s0511m':'mula_ku_12','s0512m':'mula_ku_13','s0513m':'mula_ku_14',
 's0514m':'mula_ku_15','s0515m':'mula_ku_16','s0516m':'mula_ku_17','s0517m':'mula_ku_18','s0518m':'mula_ku_19','s0519m':'mula_ku_20','s0520m':'mula_ku_21',
 'abh01m':'mula_bi_01','abh02m':'mula_bi_02','abh03m1':'mula_bi_03','abh03m2':'mula_bi_04','abh03m3':'mula_bi_05','abh03m4':'mula_bi_06_01','abh03m5':'mula_bi_06_02',
 'abh03m6':'mula_bi_06_03','abh03m7':'mula_bi_07_01','abh03m8':'mula_bi_07_02','abh03m9':'mula_bi_07_03','abh03m10':'mula_bi_07_04','abh03m11':'mula_bi_07_05',
 'vin01a':{1:'attha_vi_01_01',2:'attha_vi_01_02'},'vin02a1':'attha_vi_02','vin02a2':'attha_vi_03','vin02a3':'attha_vi_04','vin02a4':'attha_vi_05',
 's0101a':'attha_di_01','s0102a':'attha_di_02','s0103a':'attha_di_03','s0201a':{1:'attha_ma_01_01',2:'attha_ma_01_02'},'s0202a':'attha_ma_02','s0203a':'attha_ma_03',
 's0301a':'attha_sa_01','s0302a':'attha_sa_02','s0303a':'attha_sa_03','s0304a':'attha_sa_04','s0305a':'attha_sa_05',
 's0401a':'attha_an_01','s0402a':'attha_an_02','s0403a':'attha_an_03','s0404a':'attha_an_04',
 's0501a':'attha_ku_01','s0502a':{1:'attha_ku_02_01',2:'attha_ku_02_02'},'s0503a':'attha_ku_03','s0504a':'attha_ku_04','s0505a':{1:'attha_ku_05_01',2:'attha_ku_05_02'},
 's0506a':'attha_ku_06','s0507a':'attha_ku_07','s0508a1':'attha_ku_08_01','s0508a2':'attha_ku_08_02','s0509a':'attha_ku_09','s0510a':{1:'attha_ku_10',2:'attha_ku_11'},
 's0511a':'attha_ku_12','s0512a':'attha_ku_13','s0517a':{1:'attha_ku_18_01',2:'attha_ku_18_02'},'s0519a':'attha_ku_20',
 's0513a1':'attha_ku_zat_01','s0513a2':'attha_ku_zat_02','s0513a4':{4:'attha_ku_zat_04',5:'attha_ku_zat_05'},'s0514a1':'attha_ku_zat_05','s0514a2':'attha_ku_zat_06','s0514a3':'attha_ku_zat_07',
 'abh01a':'attha_bi_01','abh02a':'attha_bi_02','abh03a':'attha_bi_03',
 'vin01t1':'tika_vi_01','vin01t2':'tika_vi_02','vin02t':'tika_vi_03','vin06t':'tika_vi_04','vin07t':{1:'tika_vi_05',2:'tika_vi_06'},
 's0104t':'tika_di_01_02','s0105t':'tika_di_01_03','s0102t':'tika_di_02','s0103t':'tika_di_03',
 'abh01t':'tika_bi_01','abh02t':'tika_bi_02_01','abh03t':'tika_bi_03'}
meta=json.load(open(D+'vri/vri-meta.json'))
vols=collections.defaultdict(set); UV=[]
for s in range(meta['shards']):
    for u in json.loads(gzip.decompress(base64.b64decode(open(D+f'vri/vri-s{s}.txt').read()))):
        UV.append(u); m=re.match(r'(\d+)\.',u[1] or '')
        if m: vols[int(u[0])].add(int(m.group(1)))
vri={}
for i,b in enumerate(B):
    key=b['f'].split('.')[0]; r=RULE.get(key)
    if not r: continue
    if key=='abh02t' and 'anuṭīkā' in b['b']: continue
    d={}
    for v in vols[i]:
        t=r.get(v) if isinstance(r,dict) else r
        if t in pbi: d[v]=pbi[t]
    if d: vri[i]=d
# 닛사야 OCR 단락 → VRI 단락(M쪽)
def fold(t):
    t=unicodedata.normalize('NFD',t); t=''.join(c for c in t if not unicodedata.combining(c)); return re.sub(r'[^a-z]','',t.lower())
byb=collections.defaultdict(dict)
for u in UV:
    if u[3]: byb[int(u[0])].setdefault(str(u[3]),[]).append(u)
def toks(t): return {w for w in (fold(x) for x in re.split(r'[\s\-–,.;:()?!‘’“”"\'\[\]{}*=/|]+',t)) if len(w)>=5}
# 책마다 단락(§)별 낱말 색인
PT={};IDX=collections.defaultdict(lambda: collections.defaultdict(set))
for bi,d in byb.items():
    for para,us in d.items():
        T=toks(' '.join(v[5] for v in us)); PT[(bi,para)]=T
        for w in T: IDX[bi][w].add(para)
G=collections.defaultdict(set)
for bi,ix in IDX.items():
    for w in ix: G[w].add(bi)
nm=json.load(open(D+'nsy/nsy-meta.json'))
NS=[json.loads(gzip.decompress(base64.b64decode(open(D+f'nsy/nsy-s{k}.txt').read()))) for k in range(nm['shards'])]
byab=collections.defaultdict(list)
for s in NS:
    for u in s: byab[u[1]].append(u)
def best(bi,T):
    ix=IDX[bi];sc=collections.Counter()
    for w in T:
        ps=ix.get(w)
        if ps and len(ps)<=60:
            for q in ps: sc[q]+=1
    if not sc: return None
    q,n=sc.most_common(1)[0]
    return q if n>=3 and n>=0.4*len(T) else None
def bestn(bi,T):
    ix=IDX[bi];sc=collections.Counter()
    for w in T:
        ps=ix.get(w)
        if ps and len(ps)<=60:
            for q in ps: sc[q]+=1
    if not sc: return 0
    n=sc.most_common(1)[0][1]
    return n if n>=3 and n>=0.4*len(T) else 0
# 닛사야 OCR 책 약호 → 6차 결집본 파일(앞부분). 약호 표준에 따라 손으로 정함. 자따까 주석서 닛사야는 게송(성전 s0513m·s0514m)도 담고 있어 함께 넣음(2026-11-29). 단락은 글 대조로 다시 확인.
EXP={'A-i':'s0401m','A-ii':'s0402m1','A-iii':'s0402m2','A-iv':'s0402m3','A-v':'s0403m1','A-vi':'s0403m2','A-vii':'s0403m3',
 'A-viii':'s0404m1','A-ix':'s0404m2','A-x':'s0404m3','A-xi':'s0404m4','Abh-ṭ':'e0810n','Abhidh-av-nt':'abh06t abh08t','Abhidh-s-t':'abh07t',
 'Ap-a':'s0510a','Ap-i':'s0510m1','Ap-ii':'s0510m2','Ap-iii':'s0510m2','As':'abh01a','As-mt':'abh01t','Bv':'s0511m','Bv-a':'s0511a',
 'Cp':'s0512m s0512a','D-i':'s0101m','D-ii':'s0102m','D-iii':'s0103m','Dhatuk':'abh03m1','Dhatuk-a':'abh03a','Dhatuk-mt':'abh03t',
 'Dhp':'s0502m','Dhp-a':'s0502a','Dhs':'abh01m','It':'s0504m','It-a':'s0504a','Ja-a-i':'s0513a1 s0513m','Ja-a-ii':'s0513a2 s0513m',
 'Ja-a-iv':'s0513a3 s0513a4 s0513m','Ja-a-v':'s0514a1 s0514m','Ja-a-vi':'s0514a2 s0514m','Ja-a-vi-b':'s0513a4 s0514a2 s0514m','Ja-a-vii':'s0514a3 s0514m','Ja-i':'s0513a1 s0513m',
 'Khp':'s0501m s0501a','Khuddas':'vin13t','Mūlasikk':'vin13t','Mūlasikk-t':'vin13t','Kkh':'vin04t','Kkh-nt':'vin09t','Kkh-pt':'vin09t vin04t',
 'Kv':'abh03m3','Kv-a':'abh03a','Kv-mt':'abh03t','M-i':'s0201m','M-ii':'s0202m','M-iii':'s0203m','Mil':'s0518m','Mp-i':'s0401a',
 'Mp-ii':'s0402a','Mp-iii':'s0402a','Mp-iv':'s0402a','Mp-v':'s0403a','Mp-vi':'s0403a','Mp-vii':'s0403a','Mp-viii':'s0404a','Mp-ix':'s0404a',
 'Mp-x':'s0404a','Mp-xi':'s0404a','Nett':'s0519m','Nett-a':'s0519a','Nidd-i':'s0515m','Nidd-ii':'s0516m','Paṭis':'s0517m','Paṭis-a':'s0517a',
 'Paṭṭh-a':'abh03a','Paṭṭh-anuṭ':'abh05t','Paṭṭh-mt':'abh03t','Pet':'s0520m','Pj-i':'s0501a','Pj-ii':'s0505a','PmtDīp':'e0301n',
 'Pp':'abh03m2','Pp-a':'abh03a','Pp-mt':'abh03t','Ps-i':'s0201a','Ps-ii':'s0202a','Ps-iii':'s0203a','Pv':'s0507m','Pv-a':'s0507a',
 'S-i':'s0301m','S-ii':'s0302m','S-iii':'s0303m','S-iv':'s0304m','S-v':'s0305m','Sn':'s0505m','Sp-i':'vin01a','Sp-ii':'vin02a1','Sp-ii-b':'vin02a1',
 'Sp-iii':'vin02a2','Sp-iv':'vin02a3','Sp-v':'vin02a4','Sp-t-i-a':'vin01t1','Sp-t-i-b':'vin01t2','Sp-t-ii':'vin02t',
 'Spk-i':'s0301a','Spk-ii':'s0302a','Spk-iii':'s0303a','Spk-iv':'s0304a','Spk-v':'s0305a','Sv-i':'s0101a','Sv-ii':'s0102a','Sv-iii':'s0103a',
 'Sv-nt-i':'s0104t','Sv-nt-ii':'s0105t','Sv-pt-ii':'s0102t','Th':'s0508m','Th-a-i':'s0508a1','Th-a-ii':'s0508a2','Thī':'s0509m','Thī-a':'s0509a',
 'Ud':'s0503m','Ud-a':'s0503a','Vibh':'abh02m','Vibh-a':'abh02a','Vibh-mt':'abh02t','Vin-alaṅke':'vin08t','Vin-i':'vin01m','Vin-ii':'vin02m1',
 'Vin-ii-b':'vin02m1','Vin-iii':'vin02m2','Vin-iv':'vin02m3','Vin-v':'vin02m4','VinSaṅg-a':'vin05t','Vism-i':'e0101n','Vism-ii':'e0102n',
 'Vism-mht-i':'e0103n','Vism-mht-ii':'e0104n','Vv':'s0506m','Vv-a':'s0506a','Yam-a':'abh03a','Yam-mt':'abh03t'}
for x in ('bkn','cv','mv','pac','pr','prj'): EXP['Vjb-'+x]='vin06t'
for x in ('i','ii','iii','iv','v'): EXP['Vmv-'+x]='vin07t'
abbr2b={ab:[i for i,b in enumerate(B) if b['f'].split('.')[0] in v.split()] for ab,v in EXP.items()}
PG={}
for (bi,para),_ in PT.items():
    for v in byb[bi][para]:
        m=re.match(r'(\d+)\.(\d+)',v[1] or '')
        if m: PG[(bi,para)]=(int(m.group(1)),int(m.group(2))); break
nsyu=[];hit=0;tot=0;cache={}
PARA={}  # (닛사야 조각 위치) → (VRI 책 번호, §) : 원문 검색 결과에 「닛사야 원문」을 보이는 데 씀
for k_,s in enumerate(NS):
    arr=[]
    for i_,u in enumerate(s):
        tot+=1; val=0; T=toks(u[4]) if len(u)>4 else set()
        if len(T)>=3:
            r=[(bestn(bi,T),bi) for bi in abbr2b.get(u[1],[])]
            r=[x for x in r if x[0]]
            if r:
                bi=max(r)[1]; q=best(bi,T)
                if q: PARA[(k_,i_)]=(bi,q)
                g=PG.get((bi,q)) if q else None
                if g and bi in vri and g[0] in vri[bi]: val=[vri[bi][g[0]],g[1]]
        if val: hit+=1
        arr.append(val)
    nsyu.append(arr)
# 앞뒤 문단(±6)의 쪽과 10쪽 넘게 어긋나는 것은 잘못 짝지은 것으로 보고 뺌
import statistics
by=collections.defaultdict(list)
for k,s_ in enumerate(NS):
    for i,u in enumerate(s_):
        v=nsyu[k][i]
        if v and str(u[2]).isdigit(): by[u[1]].append((int(u[2]),k,i,v[0],v[1]))
drop=0
for ab,L in by.items():
    L.sort()
    for j,(pa,k,i,b,p) in enumerate(L):
        W=[x[4] for x in L[max(0,j-6):j+7] if x[3]==b and x[1:3]!=(k,i)]
        if len(W)>=4 and abs(p-statistics.median(W))>10: nsyu[k][i]=0; drop+=1; hit-=1; PARA.pop((k,i),None)
print('dropped outliers',drop)
# 원문 단락 → 닛사야 조각 목록 data/nsy/nsy-vri.txt : {"책번호|§": [[조각 파일, 순번], …]}
RV=collections.defaultdict(list)
for (k_,i_),(bi,q) in sorted(PARA.items()): RV[f'{bi}|{q}'].append([k_,i_])
open(D+'nsy/nsy-vri.txt','w').write(base64.b64encode(gzip.compress(json.dumps(RV,separators=(',',':')).encode(),9)).decode())
print('nissaya pieces linked to VRI paragraphs',len(PARA),'paragraphs',len(RV))
obj={'pb':pb,'vri':vri,'map':mapo,'nsy':NSY,'nsyu':nsyu}
open(D+'nsy/nsy-scan.txt','w').write(base64.b64encode(gzip.compress(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode(),9)).decode())
print('pali books',len(pb),'nissaya books',len(NSY),'vri books mapped',len(vri),'abbr mapped',len(abbr2b),'/',len(byab),'nsy units with page',hit,'/',tot)
print('no rule',sorted(set(byab)-set(EXP)))
