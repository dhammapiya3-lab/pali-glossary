import re,sys,json,csv,struct,subprocess,bisect as B,collections
NSY='/home/claude/dn/bio/NsyUni/142.txt'; VRI='/tmp/abh03m7.mul.xml'
TAB='/home/claude/pali-glossary/tools/msy_mohti/add_064_137/p137.tsv'
def norm(s):
    s=s.replace('ါ','ာ').replace('၀','ဝ').replace('ဉ','ဥ').replace('ဋ္ဌ','ဌ').replace('ဿ','သ')
    return re.sub(r'[^က-ဪာ-ှ]|[့်္း]','',s)
t=open(NSY,encoding='utf-8').read()
NT=[];NP=[]
for m in re.finditer(r'(\S+)~',t):
    w=norm(m.group(1))
    if w in('','လ','ပေ'): continue
    NT.append(w);NP.append(m.start())
x=open(VRI,encoding='utf-8').read(); x=re.sub(r'<note>.*?</note>','',x,flags=re.S)
VT=[];VPg=[];cur=0;bounds={}
for m in re.finditer(r'<pb ed="M" n="1\.(\d+)"/>|<[^>]+>|([^<]+)',x):
    if m.group(1): cur=int(m.group(1)); bounds.setdefault(cur,len(VT)); continue
    if m.group(2):
        s=re.sub(r'\.\.\.\s*ပေ\s*\.\.\.|ပေ\s*\.\.\.','',m.group(2))
        for w in re.split(r'[\s\-–၊။\(\)\.,;:\'"‘’“”]+',s):
            w=norm(w)
            if w and w not in('ပေ',): VT.append(w);VPg.append(cur)
voc={}
def ids(L): return [voc.setdefault(w,len(voc)) for w in L]
NI=ids(NT);VI=ids(VT)
rows=list(csv.reader(open(TAB),delimiter='\t'))[1:]
pg=sorted((int(r[5]),int(r[6]),int(r[1])) for r in rows if r[3]=='쪽 표시' and r[5]); starts=[s for s,_,_ in pg]
def page_of(tp):
    j=B.bisect_right(starts,tp)-1
    return pg[j][2] if j>=0 and pg[j][0]<=tp<pg[j][1] else None
segs=[(1,100),(251,263),(351,450),(501,550)]
print('NT',len(NT),'VT',len(VT))
align=[-1]*len(NT)
for a,z in segs:
    lo=min(s for s,e,p in pg if a<=p<=z); hi=max(e for s,e,p in pg if a<=p<=z)
    i0=B.bisect_left(NP,lo); i1=B.bisect_left(NP,hi)
    A=NI[i0:i1]
    open('in.bin','wb').write(struct.pack('ii',len(A),len(VI))+struct.pack(f'{len(A)}i',*A)+struct.pack(f'{len(VI)}i',*VI))
    r=subprocess.run(['./dp','in.bin','out.bin'],capture_output=True,text=True); print(a,z,len(A),r.stderr.strip())
    o=struct.unpack(f'{len(A)}i',open('out.bin','rb').read())
    for k,v in enumerate(o): align[i0+k]=v
json.dump({'align':align,'NP':NP,'VPg':VPg,'bounds':bounds},open('dp.json','w'))
# M쪽 시작 → 닛사야 토큰
inv=collections.defaultdict(list)
for i,v in enumerate(align):
    if v>=0: inv[v].append(i)
mv=sorted(inv)
res=[]
for M,b in sorted(bounds.items()):
    k=B.bisect_left(mv,b)
    if k>=len(mv): res.append([M,None,'']); continue
    v=mv[k]; i=inv[v][0]
    # 확신: 앞뒤 20 VRI 토큰 안에서 맞은 토큰 수
    near=sum(1 for q in range(b-15,b+15) if q in inv)
    if v-b>30: res.append([M,None,f'다음 맞춤 {v-b}토큰 뒤']); continue
    res.append([M,page_of(NP[i]),near,NP[i]])
json.dump(res,open('dp_res.json','w'),ensure_ascii=False)
ok=[r for r in res if r[1]]
print('mapped',len(ok))
print([(r[0],r[1],r[2]) for r in ok])
