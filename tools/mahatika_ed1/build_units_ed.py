"""우리 교정판 대복주 닛사야 1권(pali-glossary-work nsy-editions/mahatika-ed1, assemble.py가 만든 out/ed.pkl) → 곁 사이트 문단 (2026-12-24)
실행: python3 build_units_ed.py <ed.pkl> <나갈 u_ed.json> <옛 msy 014 문단 json(원문 쪽 견주기용)>
문단 꼴: [책 이름, '우리 교정판 대복주 1권', 문단 번호, 글, 각주·편집자 주, 'ed', '', 원문쪽, '', ['n:127', PDF, 인쇄, 0, '1-555-53']]
글 속 표시: ‹인쇄 N쪽› = 인쇄 쪽이 시작하는 자리(낱말 가운데면 그 낱말 뒤) · ⁽၁⁾ = 인쇄본 각주 · *¹ = 인쇄본 오식(편집자 주). 머리줄은 넣지 않음."""
import pickle,json,sys,re,bisect
T,MARK,HDR,FOOT,corr,BK,NF,S=pickle.load(open(sys.argv[1],'rb'))
T=T.replace('( ','(').replace(' )',')')
SUP='⁰¹²³⁴⁵⁶⁷⁸⁹'; sup=lambda n:''.join(SUP[int(c)] for c in str(n)); ism=lambda c:ord(c)>=0xF0000
MD='၀၁၂၃၄၅၆၇၈၉'
# 1) 조각: 글자 흐름 + 사건
out=[]; notes={}; page=None; ecount={}; pend=None; starts=[]; brk=[]; fdone=set()
def put(s): out.append(s)
L=0
def emit(s):
    global L; out.append(s); L+=len(s)
ev=[]   # (글 자리, 쪽, 주)
inH=False
def etext(p,x):   # 각주 글 안의 편집자 주
    r='';ex=[]
    for ch in x:
        if ch in MARK:
            m=MARK[ch]; ecount[p]=ecount.get(p,0)+1; r+='*'+sup(ecount[p]); ex.append(f"*{sup(ecount[p])} {m['a']} → {m['b']}")
        else: r+=ch
    return r,ex
def fnotes(p,s):
    if (p,s) in fdone: return []
    fdone.add((p,s)); r=[]
    for a,x in FOOT.get(p,[]):
        if a==s: r.append((p,x))
    return r
for ch in T:
    if ism(ch):
        m=MARK[ch]; k=m['k']
        if k=='G':
            page=m['p']; starts.append((L,page)); pend=page
            if not out or out[-1][-1:].isspace() : emit(f'‹인쇄 {page-53}쪽› '); pend=None
            for s,x in FOOT.get(page,[]):
                if not any(v['k']=='F' and v['p']==page and v['s']==s for v in MARK.values()): ev.append((L,page,'F',s))
        elif k=='P': brk.append((L,'P'))
        elif k=='H': brk.append((L,'H')); inH=True
        elif k=='h': brk.append((L,'h')); inH=False
        elif k=='F': emit(f"⁽{m['s']}⁾"); ev.append((L-1,m['p'],'F',m['s']))
        elif k=='E': ecount[m['p']]=ecount.get(m['p'],0)+1; n=ecount[m['p']]; emit('*'+sup(n)); ev.append((L-1,m['p'],'E',(n,m)))
        continue
    emit(ch)
    if ch==' ' and pend: emit(f'‹인쇄 {pend-53}쪽› '); pend=None
X=''.join(out); assert len(X)==L
# 편집자 주 번호는 PDF처럼 쪽마다 본문 → 각주 순서: 각주 안 오식은 본문 수를 다 센 뒤 붙임
def notes_for(a,b,first):
    r=[]
    for q,p,k,v in ev:
        if not (a<=q<b): continue
        if k=='F':
            for pp,x in fnotes(p,v):
                t,ex=etext(pp,x); r.append(f'인쇄 {pp-53}쪽 각주 {t.strip()}'); r+= [f'인쇄 {pp-53}쪽 {e}' for e in ex]
        else: n,m=v; r.append(f"인쇄 {p-53}쪽 *{sup(n)} {m['a']} → {m['b']}")
    return r
# 2) 문단 나누기: 900글자 안팎, 「။ 」 뒤(제목 앞에서는 600글자만 넘어도)
B={}
for q,k in brk: B.setdefault(q,[]).append(k)
cand=sorted({m.end() for m in re.finditer(r'။[*⁽⁾၁-၉⁰¹²³⁴-⁹]* ',X)}|{q for q in B if 'H' in B[q] or 'P' in B[q]})
cuts=[];st=0
hq=sorted(q for q in B if 'H' in B[q])
for q in cand:
    if q<=st: continue
    n=q-st; isH=q in B and 'H' in B[q]
    if n>=900 or (isH and n>=500):
        # 제목 바로 뒤에서는 자르지 않음
        if any(h<q and q-h<120 for h in hq[max(0,bisect.bisect_left(hq,q)-1):bisect.bisect_left(hq,q)]): continue
        cuts.append((st,q)); st=q
cuts.append((st,L))
if cuts[-1][1]-cuts[-1][0]<300: a=cuts[-2][0]; cuts[-2:]=[(a,L)]
# 3) 원문 쪽: 글 속 [N](미얀마판 쪽이 시작하는 자리)
mk=[[m.start(),int(''.join(str(MD.index(c)) if c in MD else '0' for c in m[1]))] for m in re.finditer(r'\[([၀-၉ဝ]+)\]',X)]
val=[v for _,v in mk]
for i in range(1,len(val)-1):
    if val[i+1]==val[i-1]+2 and val[i]!=val[i-1]+1: print('원문 쪽 고쳐 셈',val[i],'→',val[i-1]+1); val[i]=val[i-1]+1
print('원문 쪽 표시',len(mk),val[0],val[-1],'어긋난 곳',[(val[i-1],val[i]) for i in range(1,len(val)) if val[i]!=val[i-1]+1])
mp=[q for q,_ in mk]; gs=[q for q,_ in starts]
U=[]
for i,(a,b) in enumerate(cuts,1):
    t='';z=a
    for q in sorted(q for q in B if a<=q<b):
        t+=X[z:q].rstrip(' ')if z<q else ''; z=q
        if t: t+='\n'
    t+=X[z:b]; t=re.sub(r'\n(‹인쇄 \d+쪽›) \n',r'\n\1 ',re.sub(r'\n{2,}','\n',t)).strip()
    f=len(X[a:b])-len(X[a:b].lstrip())
    p=starts[bisect.bisect_right(gs,a+f)-1][1]
    j=bisect.bisect_right(mp,a)-1
    U.append(['ဝိသုဒ္ဓိမဂ္ဂမဟာဋီကာနိဿယ (ပ)','우리 교정판 대복주 1권',str(i),t,'\n'.join(notes_for(a,b,i==1)),'ed','',val[j] if j>=0 else 0,'',['n:127',p,p-53,0,'1-555-53']])
# 인쇄본에 [N] 표시가 빠진 쪽(95)은 인쇄 쪽 머리줄의 미얀마판 쪽 번호로 채움
for u in U:
    h=re.search(r'\(([၀-၉ဝ]+)-',HDR.get(u[9][1],'')); h=h and int(''.join(str(MD.index(c)) if c in MD else '0' for c in h[1]))
    if h and h not in val and u[7]==h-1: print('머리줄로 채움',u[2],u[7],'→',h); u[7]=h
json.dump(U,open(sys.argv[2],'w'),ensure_ascii=False)
# 4) 확인: 표시를 뺀 글 = 교정판 본문
c=lambda s:re.sub(r'\s','',re.sub(r'‹인쇄 \d+쪽›|⁽[^⁾]*⁾|\*[⁰¹²³⁴-⁹]+','',s))
want=re.sub(r'\s','',''.join(x for x in T if not ism(x))); got=c(''.join(u[3] for u in U))
print('문단',len(U),'글자',len(X),'본문 같음',want==got,'쪽 표시',len(re.findall('‹인쇄',''.join(u[3] for u in U))),'각주',sum(u[4].count(' 각주 ') for u in U),'/',sum(map(len,FOOT.values())),'오식 주',sum(u[4].count(' → ') for u in U))
ln=[len(u[3]) for u in U]; print('길이',min(ln),max(ln),sum(ln)//len(ln))
old=json.load(open(sys.argv[3])); d={}
for u in old: d.setdefault(u[9][1],u[7])
bad=[(u[2],u[9][1],u[7],d[u[9][1]]) for u in U if u[9][1] in d and abs(u[7]-d[u[9][1]])>1]; print('옛 문단 원문 쪽과 2 넘게 다름',bad[:10],len(bad))
