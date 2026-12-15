import re,json,bisect,collections,base64,gzip,sys,os
exec(open('match2.py').read().split('# ---- regenerate units')[0])
from lib import shards
# equivalence pmp id <-> nsyuni
EQ={}
for s,L in shards():
    for u in L:
        if len(u)<9: continue
        m=re.match(r'IAPT palimyanmarpitaka (\S+) \(= NsyUni (\d{3})\)$',u[1])
        if m: EQ[m.group(1)]='nsyuni:'+m.group(2)
        m=re.match(r'IAPT NsyUni (\d{3})$',u[1])
        if m and str(u[8]).startswith('mula_'): EQ.setdefault(u[8],'nsyuni:'+m.group(1))
    if s>60: break
need=set()
for k in ROWS:
    if k.startswith('pmp:'): need.add(k[4:])
for b,n in EQ.items():
    if n in ROWS: need.add(b)
print(sorted(need))
D2=str.maketrans('၀၁၂၃၄၅၆၇၈၉','0123456789')
MAP=collections.defaultdict(lambda: collections.defaultdict(dict))   # pb -> book -> {M: pdf}
stat=collections.Counter()
for b in sorted(need):
    k='pmp:'+b
    if not loadsrc(k): print('no src',b); continue
    pl=plain(open(src(k),encoding='utf-8').read()); T0,IDX=TXT[k]
    for mm in re.finditer(r'\[စာမျက်နှာ-([၀-၉0-9]+)\]',pl):
        N=int(mm.group(1).translate(D2)); pos=mm.end()
        ni=bisect.bisect_left(IDX,pos)
        hit=None
        for kk in (k,EQ.get(b)):
            if not kk or kk not in ROWS: continue
            if kk==k: p2=pos
            else:
                pn=mapto(k,kk,ni)
                if pn is None or not loadsrc(kk): continue
                I2=loadsrc(kk)[1]; p2=I2[min(pn,len(I2)-1)]
            R=ROWS[kk]; j=bisect.bisect_right(R,(p2,10**12))-1
            if j>=0 and (R[j][0]<=p2<R[j][1] or (j+1<len(R) and R[j+1][2]==R[j][2] and p2<R[j+1][0] and p2-R[j][0]<8000)):
                hit=R[j]; break
        if not hit: stat['nohit']+=1; continue
        a,z,book,pdf,pp,meth=hit
        if meth in('글 못 찾음','표시 없음'): stat['weak']+=1; continue
        MAP[b][book].setdefault(N,pdf); stat['ok']+=1
print(stat)
json.dump({b:{bk:v for bk,v in d.items()} for b,d in MAP.items()},open('mainmap.json','w'))
for b,d in sorted(MAP.items()): print(b,{bk:len(v) for bk,v in d.items()})
