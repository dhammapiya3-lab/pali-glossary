import re,glob,sys,json
D=str.maketrans('၀၁၂၃၄၅၆၇၈၉ဝ','01234567890')
b=sys.argv[1]; cand={}
for f in sorted(glob.glob(f'/home/claude/m/hdr/{b}/*.txt')):
    p=int(f[-8:-4]); L=[l.strip() for l in open(f).read().splitlines() if l.strip()][:3]
    c=[]
    for l in L:
        for m in re.findall(r'^([၀-၉ဝ]{1,4})\s',l)+re.findall(r'\s([၀-၉ဝ]{1,4})$',l): c.append(int(m.translate(D)))
    cand[p]=c
# 받는 기준: 후보 n의 차이 d=p-n이 ±3쪽 안 다른 쪽 후보의 차이와 같을 때
acc={}
for p,c in cand.items():
    for n in c:
        d=p-n
        if any((p+k) in cand and any((p+k)-m==d for m in cand[p+k]) for k in (-3,-2,-1,1,2,3)):
            acc[p]=n; break
json.dump({'cand':cand,'acc':acc},open(f'/home/claude/m/hdr_{b}.json','w'))
print(len(cand),len(acc))
import collections
print(collections.Counter(p-n for p,n in acc.items()).most_common(8))
# 2단계: 둘레(±15쪽) 가장 흔한 차이에서 ±2 안인 것만 남기고, 앞뒤 쪽이 같은 차이면 그 사이 쪽은 그 차이로 채움(추정)
P=sorted(cand); fin={}
for p in P:
    W=[q-acc[q] for q in acc if abs(q-p)<=15]
    if not W: continue
    md=collections.Counter(W).most_common(1)[0][0]
    for n in cand[p]:
        if abs((p-n)-md)<=2 and p in acc and acc[p]==n: fin[p]=(n,'읽음')
for p in P:
    if p in fin: continue
    A=[q for q in fin if q<p and p-q<=3]; B=[q for q in fin if q>p and q-p<=3]
    if A and B:
        qa=max(A); qb=min(B); da=qa-fin[qa][0]; db=qb-fin[qb][0]
        if da==db: fin[p]=(p-da,'앞뒤 쪽으로 추정')
json.dump({str(k):v for k,v in fin.items()},open(f'/home/claude/m/hdrfin_{b}.json','w'),ensure_ascii=False)
print('final',len(fin),collections.Counter(v[1] for v in fin.values()),collections.Counter(p-v[0] for p,v in fin.items()).most_common(6))
