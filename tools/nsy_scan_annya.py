#!/usr/bin/env python3
"""마하시 사야도 『청정도론 대복주석서 닛사야』(pndaza/annya_nissaya 127~130)의 앱 대응표를
data/nsy/nsy-scan.txt 에 덧붙인다(2026-12-15, 사용자 결정 「넣기」).

근거: github.com/pndaza/annya_nissaya (우리 사본 dhammapiya3-lab/annya_nissaya, 갈래 main, b2014d2)
      assets/database/annya_nsy.db 표 pali_nsy_page_map — 원문 annya_bi_03·04(청정도론 대복주석서
      미얀마판 1·2권 쪽) → 닛사야 127~130 PDF 쪽.
우리 VRI 책: e0103n(Visuddhimagga-mahāṭīkā 1권, M 1.xxxx) / e0104n(2권, M 2.xxxx).
이 책들은 OCR·실제 쪽(nsy-real) 대조를 하지 않았다 — 링크는 「앱 대응표의 쪽(근처 PDF 쪽)」.
nsy_scan_build.py 를 다시 돌리면 이 몫이 빠지므로 그 뒤에 이 도구를 다시 돌린다.

실행: python3 -I tools/nsy_scan_annya.py <annya_nsy.db> <127~130 PDF가 있는 폴더> data
키: n:127 … n:130  (n = annya_nissaya)
"""
import sqlite3,json,gzip,base64,sys,os,collections
DBP,PDF,D=sys.argv[1],sys.argv[2].rstrip('/')+'/',sys.argv[3].rstrip('/')+'/'
F=D+'nsy/nsy-scan.txt'
o=json.loads(gzip.decompress(base64.b64decode(open(F).read())))
BOOKS=['127','128','129','130']
PB={'annya_bi_03':('e0103n',1),'annya_bi_04':('e0104n',2)}
# 이미 덧붙인 몫이 있으면 지우고 다시(같은 결과가 나오게)
for k in [k for k in o['nsy'] if k.startswith('n:')]: del o['nsy'][k]
for i,b in enumerate(o['pb']):
    if b in PB: o['map'][str(i)]=[x for x in o['map'].get(str(i),[]) if not x[0].startswith('n:')]
c=sqlite3.connect(DBP)
for i,n,cat in c.execute('select id,name,category from nsy_books'):
    if i in BOOKS: o['nsy']['n:'+i]=['annya_nissaya',i,n,os.path.getsize(f'{PDF}{i}.pdf')]
M=collections.defaultdict(lambda: collections.defaultdict(dict))
for b,p,ni,np_ in c.execute('select pali_book_id,pali_book_page_number,nsy_book_id,nsy_book_page_number from pali_nsy_page_map'):
    if b in PB and ni in BOOKS and np_: M[b]['n:'+ni][int(p)]=int(np_)
B=json.load(open(D+'vri/vri-books.json'))['books']
for b,(f,vol) in PB.items():
    if b not in o['pb']: o['pb'].append(b)
    pi=o['pb'].index(b)
    L=o['map'].setdefault(str(pi),[])
    for key,pp in sorted(M[b].items()):
        a,z=min(pp),max(pp); L.append([key,a,[pp.get(x,0) for x in range(a,z+1)]])
    vi=[i for i,x in enumerate(B) if x['f'].split('.')[0]==f][0]
    o['vri'].setdefault(str(vi),{})[str(vol)]=pi
    print(b,'→ pb',pi,'VRI 책',vi,f,'권',vol,{k:len(v) for k,v in M[b].items()})
open(F,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
print('nsy keys',len(o['nsy']),'pb',len(o['pb']))
