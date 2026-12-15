#!/usr/bin/env python3
"""pndaza/annya_nissaya(빠알리 성전·주석서·복주석서 밖의 책 — añña)의 앱 대응표를
data/nsy/nsy-scan.txt 에 덧붙인다.

- 2026-12-15 05:2x: 마하시 사야도 『청정도론 대복주석서 닛사야』 127~130만 (사용자 결정 「넣기」).
- 2026-12-15 13시: 나머지 가운데 우리 6차 결집본(VRI) 책의 쪽과 앱의 원문 쪽이 같은 판인 책을 모두
  (사용자 「넣어줘」). 앱 원문 책 30개 중 19개가 VRI 책과 쪽 범위가 같다(아래 PB). 나머지 11개는
  앱이 다른 판의 쪽 번호를 쓰거나(드웨마띠까 1~129·쿳다식카 131~213·물라식카 215~234 = 빠알리만 모은 판,
  아비담맛타상가하 1~167, 아비다납빠디삐까 1~151, 웃또다야 1~35, 수보달랑까라 1~77) VRI에 책이
  없어서(삿다니띠 숫따말라, 깟짜야나사라, 삿닷타베다찐따, 무카맛따디빠니) 넣지 않는다.

근거: github.com/pndaza/annya_nissaya (우리 사본 dhammapiya3-lab/annya_nissaya, 갈래 main, b2014d2)
      assets/database/annya_nsy.db 표 pali_nsy_page_map(원문 책·쪽 → 닛사야 PDF 쪽), nsy_books(이름표).
이 책들은 OCR·실제 쪽(nsy-real) 대조를 하지 않았다 — 링크는 「앱 대응표의 쪽(근처 PDF 쪽)」.
nsy_scan_build.py 를 다시 돌리면 이 몫이 빠지므로 그 뒤에 이 도구를 다시 돌린다.

실행: python3 -I tools/nsy_scan_annya.py <annya_nsy.db> <PDF 크기 목록> data
  PDF 크기 목록 = 사본 저장소에서 `git ls-tree -r -l HEAD | grep '\\.pdf$' | awk '{print $5,$4}'`
  (줄마다 「assets/books/pdf/NNN.pdf 바이트」) — PDF를 받지 않고 크기만 안다.
키: n:NNN (n = annya_nissaya)
"""
import sqlite3,json,gzip,base64,sys,os,re,collections
DBP,SZ,D=sys.argv[1],sys.argv[2],sys.argv[3].rstrip('/')+'/'
F=D+'nsy/nsy-scan.txt'
o=json.loads(gzip.decompress(base64.b64decode(open(F).read())))
SIZE={os.path.basename(a).split('.')[0]:int(b) for a,b in (l.split() for l in open(SZ) if l.strip())}
# 앱 원문 책 → [(VRI 파일, VRI 책 이름에 든 말(없으면 그 파일의 책 모두), 미얀마판 권 번호(VRI M쪽 「권.쪽」의 권))]
# 쪽 범위를 견주어 같은 판임을 확인함(2026-12-15): 앱 첫·끝 쪽 = VRI 첫·끝 쪽.
PB={
 'annya_vi_01_02':[('vin04t',None,0)],          # 깡카위따라니 앗타까타 83~357 (VRI 드웨마띠까빠알리 권 안)
 'annya_vi_01_03':[('vin09t','purāṇa',0)],      # 깡카위따라니 뿌라나띠까 1~117
 'annya_vi_01_04':[('vin09t','abhinava',0)],    # 깡카위따라니 아비나와띠까 119~489
 'annya_vi_02':[('vin05t',None,0)],             # 위나야상가하 앗타까타 1~468
 'annya_vi_07':[('vin08t',None,1)],             # 위나얄랑까라 띠까 1권 1~424
 'annya_vi_08':[('vin08t',None,2)],             # 2권 1~434
 'annya_bi_01':[('e0101n',None,1)],             # 청정도론 1권 1~370
 'annya_bi_02':[('e0102n',None,2)],             # 청정도론 2권 1~356
 'annya_bi_03':[('e0103n',None,1)],             # 청정도론 대복주석서 1권 1~461
 'annya_bi_04':[('e0104n',None,2)],             # 2권 1~535
 'annya_bi_06':[('abh07t','vibhāvinī',0)],      # 아비담맛타위바위니 띠까 68~279
 'annya_sadda_01':[('e0802n',None,0)],          # 깟짜야나 문법 1~315
 'annya_sadda_02':[('e0805n',None,0)],          # 빠다루빠싯디 1~421
 'annya_sadda_03':[('e0801n',None,0)],          # 목갈라나 숫따빠타·문법 1~292
 'annya_sadda_05':[('e0806n',None,0)],          # 목갈라나 빤찌까 띠까 1~286
 'annya_sadda_06':[('e0807n',None,0)],          # 빠요가싯디 1~304
 'annya_sadda_07':[('e0803n',None,0)],          # 삿다니띠 빠다말라 1~418
 'annya_sadda_08':[('e0804n',None,0)],          # 삿다니띠 다뚜말라 1~391
 'annya_sadda_12':[('e0810n',None,0)],          # 아비다납빠디삐까 띠까 1~621
}
B=json.load(open(D+'vri/vri-books.json'))['books']
c=sqlite3.connect(DBP)
M=collections.defaultdict(lambda: collections.defaultdict(dict))
for b,p,ni,np_ in c.execute('select pali_book_id,pali_book_page_number,nsy_book_id,nsy_book_page_number from pali_nsy_page_map'):
    if b in PB and ni and str(np_).isdigit() and int(np_)>0: M[b]['n:'+ni][int(p)]=int(np_)
USED={k for d in M.values() for k in d}
# 이미 덧붙인 몫이 있으면 지우고 다시(같은 결과가 나오게)
for k in [k for k in o['nsy'] if k.startswith('n:')]: del o['nsy'][k]
for i,b in enumerate(o['pb']):
    if b.startswith('annya_'): o['map'][str(i)]=[x for x in o['map'].get(str(i),[]) if not x[0].startswith('n:')]
# 앱 이름표가 틀린 것(표제지 그림으로 확인): 017 「တောင်မြို့」 → 표제지 「ဋီကာကျော်နိဿယ」(아신 자나까비왕사, 2000년
# 마하간다용 사뻬 — claude/닛사야_판본정보.md 3절 2026-12-15 08:2x). 018·019 「မေဒိနီ」는 표제지와 맞음.
NAMEFIX={'017':'ဋီကာကျော်နိဿယ'}
for i,n in c.execute('select id,name from nsy_books'):
    if 'n:'+i in USED: o['nsy']['n:'+i]=['annya_nissaya',i,NAMEFIX.get(i,n),SIZE[i]]
for b,targets in PB.items():
    if b not in o['pb']: o['pb'].append(b)
    pi=o['pb'].index(b)
    L=o['map'].setdefault(str(pi),[])
    for key,pp in sorted(M[b].items()):
        a,z=min(pp),max(pp); L.append([key,a,[pp.get(x,0) for x in range(a,z+1)]])
    for f,word,vol in targets:
        vis=[i for i,x in enumerate(B) if x['f'].split('.')[0]==f and (word is None or word in x['b'].lower())]
        assert vis,(b,f,word)
        for vi in vis: o['vri'].setdefault(str(vi),{})[str(vol)]=pi
        print(b,'→ pb',pi,'VRI 책',vis,f,'권',vol,{k:len(v) for k,v in sorted(M[b].items())})
open(F,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
print('annya 닛사야',len(USED),'· nsy keys',len(o['nsy']),'pb',len(o['pb']))
