import csv,json,collections,statistics
SC='/home/claude/pali-glossary-work/vism-mahasi'
spans={int(k):v for k,v in json.load(open('/home/claude/vm/w/spans.json')).items()}
rows=collections.defaultdict(list)  # file -> [(pos,pdf,print,vol)]
for vol,f in [(1,'scan-v123/v1_pages.tsv'),(2,'scan-v123/v2_pages.tsv'),(3,'scan-v123/v3_pages.tsv'),(4,'scan-v4/v4_pages.tsv')]:
    for r in csv.DictReader(open(f'{SC}/{f}',encoding='utf-8'),delimiter='\t'):
        fi=r.get('입력본파일(08_visuddhimagga_)','04')
        p=r.get('입력본_글자위치','')
        if not fi or not p.strip().isdigit(): continue
        if '순서어긋남' in r['판정'] or '순서 어긋남' in r['판정']: continue
        if (fi=='00')!=(not r['인쇄쪽'].isdigit()): continue
        rows[int(fi)].append((int(p),int(r['PDF쪽']),r['인쇄쪽'],vol))
out={}; stat=collections.Counter()
for v in range(5):
    R=sorted(rows[v])
    # drop rows whose pdf goes backwards (order mismatch) - keep monotone in pdf
    M=[];
    for x in R:
        if M and (x[3],x[1])<=(M[-1][3],M[-1][1]): stat['dropped']+=1; continue
        M.append(x)
    starts=[x[0] for x in M]
    import bisect
    # gap regions: consecutive numeric prints jumping >1
    gaps={}
    plen=statistics.median([M[i+1][0]-M[i][0] for i in range(len(M)-1)]) if len(M)>1 else 0
    for i in range(len(M)-1):
        a,b=M[i],M[i+1]
        if a[2].isdigit() and b[2].isdigit() and int(b[2])-int(a[2])>1 and a[3]==b[3] and b[1]-a[1]==1:
            gaps[i]=(int(a[2]),int(b[2]),a[0],b[0]); print('gap',v,a[:3],b[:3],'chars',b[0]-a[0],'median',plen)
    res=[]
    for (s,e) in spans[v]:
        i=bisect.bisect_right(starts,s)-1
        j=bisect.bisect_right(starts,max(s,e-1))-1
        if i<0: res.append(None); stat['before']+=1; continue
        def lab(k,pos):
            x=M[k]
            if k in gaps:
                g=gaps[k]; npg=g[1]-g[0]; est=g[0]+int((pos-g[2])/(g[3]-g[2])*npg)
                if est>g[0]: return ('gap',x[3],min(est,g[1]-1),(g[0]+1,g[1]-1),x[1])
            return ('p',x[3],x[2],x[1])
        A=lab(i,s); B=lab(j,max(s,e-1))
        res.append([A,B])
    out[v]=res
    print(v,len(res),sum(1 for r in res if r is None))
print(stat)
json.dump(out,open('/home/claude/vm/w/pg.json','w'),ensure_ascii=False)
# ---- labels
def one(x):
    if x[0]=='gap': return None
    _,vol,pr,pdf=x
    return vol,pr,pdf
LAB={}
for v in range(5):
    L=[]
    sp=spans[v]
    for k,r in enumerate(out[v]):
        if r is None:
            # before first row: use first page of that file
            r=None
        if r is None: L.append(None); continue
        A,B=r; vol=A[1]
        def fm(x):  # front matter / body text piece
            return x
        if A[0]=='gap' or B[0]=='gap':
            g=A if A[0]=='gap' else B
            miss=f'{g[3][0]}~{g[3][1]}쪽은 스캔에 빠짐'
            if A[0]=='gap' and B[0]=='gap':
                pg=f'{A[2]}쪽' if A[2]==B[2] else f'{A[2]}~{B[2]}쪽'
                lab=f'{vol}권 인쇄 {pg} 무렵({miss})'; pdf=None
            elif A[0]=='gap': lab=f'{vol}권 인쇄 {A[2]}쪽 무렵~{B[2]}쪽(PDF {B[3]}쪽) ({miss})'; pdf=B[3]
            else: lab=f'{vol}권 인쇄 {A[2]}쪽(PDF {A[3]}쪽)~{B[2]}쪽 무렵 ({miss})'; pdf=A[3]
        else:
            front=not A[2].isdigit()
            if front:
                p=f'PDF {A[3]}쪽' if A[3]==B[3] else f'PDF {A[3]}~{B[3]}쪽'
                lab=f'{vol}권 앞부분(머리글) {p}'
            elif A[3]==B[3]: lab=f'{vol}권 인쇄 {A[2]}쪽(PDF {A[3]}쪽)'
            else: lab=f'{vol}권 인쇄 {A[2]}~{B[2]}쪽(PDF {A[3]}~{B[3]}쪽)'
            pdf=A[3]
        L.append([lab,vol,pdf])
    LAB[v]=L
json.dump(LAB,open('/home/claude/vm/w/lab.json','w'),ensure_ascii=False)
import random
random.seed(1)
for v in range(5):
    for k in sorted(random.sample(range(len(LAB[v])),4)): print(v,k,LAB[v][k])
print([ (k,l) for k,l in enumerate(LAB[1]) if l is None])
print(collections.Counter(('range' if '~' in l[0] else 'one') for v in LAB for l in LAB[v] if l))
print([l for v in LAB for l in LAB[v] if l and '빠' in l[0]][:5], sum(1 for v in LAB for l in LAB[v] if l and '빠' in l[0]))
