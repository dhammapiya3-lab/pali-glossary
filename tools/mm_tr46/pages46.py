# 46권 문단 → 6차 결집본 빠알리 책·쪽 (원 저장소 data/mm_split 글에 앞에서부터 차례로 맞춤; 위방가 보충 문단은 VRI abh02m 단락 시작 M쪽)
import json,re,sys,collections
from units_lib import key
TR,MMS,VIB,OUT=sys.argv[1:5]
idx=json.load(open(MMS+'/index.json'))
f2pb={v['mm']:k for k,v in idx.items() if v['mm'][:2] in ('01','02','03','04','05','06','07')}
assert len(f2pb)==46
vpp={int(k):v for k,v in json.load(open(VIB)).items()}
U=[json.loads(l) for l in open(TR)]
BOOK={}
def norm(s): return key(re.sub(r'<[^>]+>','',s)).replace('ါ','ာ').replace('်','').replace('့','')
for fid,pb in f2pb.items():
    d=json.load(open(f'{MMS}/{pb}.json',encoding='utf-8'));txt=[];starts=[];pages=[];n=0
    for p in sorted(d,key=int):
        t=norm(d[p]); starts.append(n); pages.append(int(p)); txt.append(t); n+=len(t)
    BOOK[fid]=(''.join(txt),starts,pages)
import bisect
st=collections.Counter(); cur={}; prev={}; vpara=None
NUM=str.maketrans('၀၁၂၃၄၅၆၇၈၉','0123456789')
for u in U:
    fid=u[1].split()[-1]; pb=f2pb[fid]; txt,starts,pages=BOOK[fid]; c=cur.get(fid,0)
    pg=None
    if u[4].startswith('pndaza에서 보충'):
        m=re.match(r'\s*([၀-၉]+)\s*။',u[3])
        if m: vpara=int(m.group(1).translate(NUM))
        pg=vpp.get(vpara) if vpara else None
        if pg: st['위방가 보충(VRI 단락 쪽)']+=1
    else:
        n=norm(u[3]);pos=-1
        for L in (40,24,12):
            if len(n)<L: continue
            k=n[:L]; p=txt.find(k,c)
            if p>=0 and p-c<60000: pos=p;break
        if pos<0:
            for L in (40,24):
                if len(n)>=L and txt.count(n[:L])==1: pos=txt.find(n[:L]); st['멀리서 찾음(유일)']+=1; break
        if pos>=0:
            pg=pages[bisect.bisect_right(starts,pos)-1]; cur[fid]=pos+1; st['찾음']+=1
    if pg is None:
        if fid in prev: pg=prev[fid]; st['앞 문단 쪽']+=1
        else: st['쪽 없음']+=1
    if pg is not None:
        prev[fid]=pg; u[7]=pg; u[8]=pb
with open(OUT,'w') as f:
    for u in U: f.write(json.dumps(u,ensure_ascii=False)+'\n')
print(st)
# 책마다 쪽이 거꾸로 가는 곳 수(정렬 점검)
back=collections.Counter(); last={}
for u in U:
    fid=u[1].split()[-1]
    if u[7] and fid in last and u[7]<last[fid]-1: back[fid]+=1
    if u[7]: last[fid]=u[7]
print('쪽이 2쪽 넘게 되돌아간 곳',sum(back.values()),back.most_common(8))
