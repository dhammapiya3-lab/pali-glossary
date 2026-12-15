"""본 사이트 data/nsy/nsy-scan.txt에 앙굿따라 모티 1권(064 — pndaza 스님 제공, p064a·p064b) 원문 쪽 → PDF 쪽을 더한다(2026-12-15).
palimyanmarpitaka 기본본 mula_an_01~03 글의 [စာမျက်နှာ-N] 자리를 p064.tsv(입력본 글자위치 ↔ PDF 쪽)의 그 자리 쪽으로. 다시 돌려도 같은 결과."""
import json,gzip,base64,re,bisect,csv,sys
sys.path.insert(0,'/home/claude/pali-glossary-work/nsy-msy-pages/도구'); from marktable import plain
sys.path.insert(0,'/home/claude/m/tools'); import build_side_064_137 as S
F='/home/claude/pali-glossary/data/nsy/nsy-scan.txt'
o=json.loads(gzip.decompress(base64.b64decode(open(F).read())))
KEYS=['y:064a','y:064b']
for k in KEYS: o['nsy'].pop(k,None)
for i in list(o['map']): o['map'][i]=[x for x in o['map'][i] if x[0] not in KEYS]
R={}
for x in list(csv.reader(open('/home/claude/m/p064.tsv'),delimiter='\t'))[1:]:
    if x[3] in('OCR 맞춤','어림(앞뒤 쪽 사이)'): R.setdefault(x[4][4:],[]).append((int(x[5]),int(x[6]),int(x[1])))
D2=str.maketrans('၀၁၂၃၄၅၆၇၈၉','0123456789'); add={};st={'ok':0,'no':0}
for b,L in R.items():
    L.sort(); starts=[a for a,_,_ in L]
    t=plain(open(f'/home/claude/src_iapt/raw/{b}.html',encoding='utf-8').read())
    for m in re.finditer(r'\[စာမျက်နှာ-([၀-၉0-9]+)\]',t):
        N=int(m.group(1).translate(D2)); pos=m.end(); j=bisect.bisect_right(starts,pos)-1
        if j<0 and starts[0]-pos<3000: j=0; a,z,pdf=L[0]; add.setdefault(b,{}).setdefault(N,pdf); st['ok']+=1; continue
        if j<0: st['no']+=1; continue
        a,z,pdf=L[j]
        if not(a<=pos<z or (j+1<len(L) and pos<L[j+1][0] and pos-a<8000)): st['no']+=1; continue
        add.setdefault(b,{}).setdefault(N,pdf); st['ok']+=1
o['nsy']['y:064a']=['msy_mohti_nissaya','p064a',S.INFO['m:064a'][2],S.INFO['m:064a'][3]]
o['nsy']['y:064b']=['msy_mohti_nissaya','p064b',S.INFO['m:064b'][2],S.INFO['m:064b'][3]]
o['AY']['y:064a']=o['AY']['y:064b']='모티 사야도 아신 자가라 (Ashin Jāgara)'
o['PRY']['y:064a']=[[a,b,d] for a,b,d in S.SA]; o['PRY']['y:064b']=[[a,b,d] for a,b,d in S.SB]
n=0
for b,pp in add.items():
    if b not in o['pb']: o['pb'].append(b)
    L=o['map'].setdefault(str(o['pb'].index(b)),[])
    for k,lo,hi,sh in (('y:064a',1,S.SPLIT,0),('y:064b',S.SPLIT+1,10**6,S.SPLIT)):
        q={N:v for N,v in pp.items() if lo<=v<=hi}
        if not q: continue
        a,z=min(q),max(q); arr=[];last=0
        for x in range(a,z+1): last=q.get(x,last); arr.append(last-sh if last else 0)
        L.append([k,a,arr]); n+=1
open(F,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
print(st,'entries',n,{b:(min(v),max(v),len(v)) for b,v in add.items()})
