"""우리 교정판 대복주 닛사야 2권(pali-glossary-work nsy-editions/mahatika-ed2, assemble.py가 만든 out/ed.pkl) → 곁 사이트 문단 (2026-12-28)
실행: python3 build_units_ed2.py <ed.pkl> <나갈 u_ed2.json> <옛 msy 015 문단 json(원문 쪽 견주기용)>
문단 꼴·글 속 표시는 1권(../mahatika_ed1/build_units_ed.py)과 같음. 2권에서 더한 것: 문단 갈래(N·V·Q 새 문단, v = 쪽 첫머리가 토막의 이어짐이라 줄을 바꾸지 않음), 앞 쪽에서 이어지는 각주(「…」), 여러 문단 각주(¶), 원문 쪽 표시 오식 셈"""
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
            if not out or out[-1][-1:].isspace() : emit(f'‹인쇄 {page-27}쪽› '); pend=None
            for s,x in FOOT.get(page,[]):
                if not any(v['k']=='F' and v['p']==page and v['s']==s for v in MARK.values()): ev.append((L,page,'F',s))
        elif k=='P':
            if m['t']!='v': brk.append((L,'P'))
        elif k=='H': brk.append((L,'H')); inH=True
        elif k=='h': brk.append((L,'h')); inH=False
        elif k=='F': emit(f"⁽{m['s']}⁾"); ev.append((L-1,m['p'],'F',m['s']))
        elif k=='E': ecount[m['p']]=ecount.get(m['p'],0)+1; n=ecount[m['p']]; emit('*'+sup(n)); ev.append((L-1,m['p'],'E',(n,m)))
        continue
    emit(ch)
    if ch==' ' and pend: emit(f'‹인쇄 {pend-27}쪽› '); pend=None
X=''.join(out); assert len(X)==L
# 편집자 주 번호는 PDF처럼 쪽마다 본문 → 각주 순서: 각주 안 오식은 본문 수를 다 센 뒤 붙임
def notes_for(a,b,first):
    r=[]
    for q,p,k,v in ev:
        if not (a<=q<b): continue
        if k=='F':
            for pp,x in fnotes(p,v):
                t,ex=etext(pp,x); t=re.sub(r'\s*¶+\s*',' ',t).strip(); r.append(f'인쇄 {pp-27}쪽 각주 '+(('(앞 쪽에서 이어짐) ' if v=='…' else '')+t)); r+= [f'인쇄 {pp-27}쪽 {e}' for e in ex]
        else: n,m=v; r.append(f"인쇄 {p-27}쪽 *{sup(n)} {m['a']} → {m['b']}")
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
mk=[[m.start(),int(''.join(str(MD.index(c)) if c in MD else '0' for c in m[1]))] for m in re.finditer(r'\[([၀-၉ဝ]+)(?:\*[⁰¹²³⁴-⁹]+)?\]',X)]
val=[v for _,v in mk]
# 잘못 찍힌 쪽 번호: 가장 긴 오름차순 줄기에 들지 않는 것 — 앞뒤 사이가 한 칸 비면 그 번호로, 비지 않으면 앞 번호를 이어 씀
best=[1]*len(val); prv=[-1]*len(val)
for i in range(len(val)):
    for k in range(i):
        if val[k]<val[i] and best[k]+1>best[i]: best[i]=best[k]+1; prv[i]=k
i=max(range(len(val)),key=lambda k:best[k]); good=set()
while i>=0: good.add(i); i=prv[i]
for i in range(1,len(val)-1):
    if i in good:
        if val[i]==val[i+1]==val[i-1]+2: print('원문 쪽 고쳐 셈',val[i-1],val[i],val[i+1],'→',val[i-1]+1); val[i]-=1; good.add(i+1)
        continue
    n=val[i-1]+1 if val[i+1]==val[i-1]+2 else val[i-1]; print('원문 쪽 고쳐 셈',val[i-1],val[i],val[i+1],'→',n); val[i]=n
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
    U.append(['ဝိသုဒ္ဓိမဂ္ဂမဟာဋီကာနိဿယ (ဒု)','우리 교정판 대복주 2권',str(i),t,'\n'.join(notes_for(a,b,i==1)),'ed','',val[j] if j>=0 else 0,'',['n:128',p,p-27,0,'1-612-27']])
# 인쇄본에 [N] 표시가 빠진 쪽은 인쇄 쪽 머리줄의 미얀마판 쪽 번호(그 인쇄 쪽 첫머리의 원문 쪽)로 채움
if U[0][7]==0: U[0][7]=val[0]   # 책 이름 바로 뒤가 [၂၁၈]
nh=0
for u,(a,b) in zip(U,cuts):
    h=re.search(r'\(([၀-၉ဝ]+)-',''.join(c for c in HDR.get(u[9][1],'') if not ism(c))); h=h and int(''.join(str(MD.index(c)) if c in MD else '0' for c in h[1]))
    j=bisect.bisect_right(mp,a); nx=val[j] if j<len(val) else 461
    if h and u[7]<h<nx: u[7]=h; nh+=1
print('머리줄로 채운 문단',nh)
for x,y in zip(U,U[1:]): y[7]=max(x[7],y[7])   # 표시가 빠진 원문 쪽이 다음 쪽 표시까지 이어지는 문단·머리줄 번호가 잘못 찍힌 쪽
assert all(x[7]<=y[7] for x,y in zip(U,U[1:])),'원문 쪽이 거꾸로'
json.dump(U,open(sys.argv[2],'w'),ensure_ascii=False)
# 4) 확인: 표시를 뺀 글 = 교정판 본문
c=lambda s:re.sub(r'\s','',re.sub(r'‹인쇄 \d+쪽›|⁽[^⁾]*⁾|\*[⁰¹²³⁴-⁹]+','',s))
want=re.sub(r'\s','',''.join(x for x in T if not ism(x))); got=c(''.join(u[3] for u in U))
print('문단',len(U),'글자',len(X),'본문 같음',want==got,'쪽 표시',len(re.findall('‹인쇄',''.join(u[3] for u in U))),'각주',sum(u[4].count(' 각주 ') for u in U),'/',sum(map(len,FOOT.values())),'오식 주',sum(u[4].count(' → ') for u in U))
ln=[len(u[3]) for u in U]; print('길이',min(ln),max(ln),sum(ln)//len(ln))
old=json.load(open(sys.argv[3])); d={}
for u in old: d.setdefault(u[9][1],u[7])
bad=[(u[2],u[9][1],u[7],d[u[9][1]]) for u in U if u[9][1] in d and abs(u[7]-d[u[9][1]])>1]; print('옛 문단 원문 쪽과 2 넘게 다름',bad[:10],len(bad))
