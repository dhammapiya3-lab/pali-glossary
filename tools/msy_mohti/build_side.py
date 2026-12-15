import json,csv,re,base64,gzip,collections
D='/home/claude/pali-glossary/nsy-iapt-site/data/'
def r(p): return json.loads(gzip.decompress(base64.b64decode(open(D+p).read())))
def w(p,o): open(D+p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
L=[l.rstrip('\n').split('\t') for l in open('/home/claude/msy_list.tsv')]
summ={x[0]:x for x in csv.reader(open('<pali-glossary-work>/nsy-msy-pages/표/요약.tsv'),delimiter='\t')}
CONF={'014','019','031','038'}
scan=r('n-scan.txt')
BOOK={}
for pid,size,pages,fname in L:
    n=pid[1:]; k='m:'+n
    name=re.sub(r'^\S+ - ','',fname[:-4]); name=re.sub(r'\(\s*(.*?)\s*\)',r'(\1)',re.sub(r'\s+',' ',name)).strip()
    scan['nsy'][k]=['msy_mohti_nissaya',pid,name,int(size)]
    if n=='092': au=''
    elif n in CONF: au='모티 사야도 아신 자가라 (Ashin Jāgara) — 이 권 끝맺음에서 확인'
    else: au='모티 사야도 아신 자가라 (Ashin Jāgara) (추정 — 같은 모티 판 다른 권의 표제지·끝맺음 근거)'
    if au: scan['A'][k]=au
    d=int(summ[pid][4].split()[0]); o=f"1-{pages}-{'m'+str(-d) if d<0 else d}"
    BOOK[pid]=(k,o)
w('n-scan.txt',scan)
m=json.load(open('match2.json'))
by=collections.defaultdict(dict)
for key,(book,pdf,pp,meth,kk) in m.items():
    s,i=map(int,key.split(',')); by[s][i]=(book,pdf,pp,meth)
meta=json.load(open(D+'n-meta.json'))
st=collections.Counter()
for s,U in by.items():
    S=r(f'n-s{s}.txt')
    for i,(book,pdf,pp,meth) in U.items():
        u=S[i]; k,o=BOOK[book]
        kind=3 if meth in('어림(앞뒤 쪽 사이)','사이') else 0
        v=[k,pdf,pp,kind,o]
        if len(u)==9: u.append(v); st['new']+=1
        else:
            st['replace' if u[9] else 'fill']+=1; u[9]=v
        st[kind]+=1
    w(f'n-s{s}.txt',S)
print(st,len(by))
