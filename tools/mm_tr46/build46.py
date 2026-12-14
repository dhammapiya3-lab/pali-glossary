"""성전 미얀마어 번역 46권(sayadawtejinda/tipitaka 원 저장소 글 바탕) → 곁 사이트 문단.
T: abed0b1 data/0[1-7]_*.html 25개 + eb387ca^ 21개 / P: pndaza/tipitaka_myanmar_cross_plaform assets/books(위방가 466~546 보충) / 판정표: pali-glossary-work compare-3/판정_전체.tsv
한 줄 = [책 제목(미얀마어), 출처 키, 순번, 본문, 메모, 'mmtr', 제목줄, 0, ''] (메모: 'pndaza에서 보충' 또는 고친 곳)"""
import re,json,sys,html,unicodedata,os,collections
from units_lib import key
TD,T21,PD,JUDGE,OUT=sys.argv[1:6]
BLK=re.compile(r'<(h[1-6]|p|li|dt|ph3)\b[^>]*>',re.I)
def units_of(s):
    s=unicodedata.normalize('NFC',s).replace('\xa0',' ')
    s=re.sub(r'(?is)<head.*?</head>','',s)
    ms=list(BLK.finditer(s)); out=[]
    for i,m in enumerate(ms):
        end=ms[i+1].start() if i+1<len(ms) else len(s)
        body=s[m.end():end]
        t=re.sub(r'<br\s*/?>',' / ',body,flags=re.I)
        t=html.unescape(re.sub(r'<[^>]+>','',t)); t=re.sub(r'\s+',' ',t).strip(' /')
        if t: out.append((m.group(1).lower(),t))
    return out
def title_of(s):
    m=re.search(r'<title>(.*?)</title>',s,re.S); return html.unescape(m.group(1)).strip() if m else ''
files=sorted([(f,TD) for f in os.listdir(TD) if re.match(r'0[1-7]_.*\.html$',f)]+[(f,T21) for f in os.listdir(T21)])
assert len(files)==46,len(files)
# 고칠 곳
fix=collections.defaultdict(list)
for l in open(JUDGE,encoding='utf-8').read().split('\n')[1:]:
    c=l.split('\t')
    if len(c)<7: continue
    if c[2]=='W·T 틀림': fix[c[0]].append((c[6],c[4],'pndaza 글로 고침(ရ→၇ 잘못)'))
    elif c[2]=='P·T 틀림': fix[c[0]].append((c[6],c[5],'위키문헌 글로 고침'))
NUM=str.maketrans('၀၁၂၃၄၅၆၇၈၉','0123456789')
def pnum(t):
    m=re.match(r'\s*([၀-၉]+)\s*။',t); return int(m.group(1).translate(NUM)) if m else None
log=collections.Counter(); out=[]; fixlog=[]
for f,d in files:
    fid=f[:-5]; s=open(os.path.join(d,f),encoding='utf-8').read(); ttl=title_of(s)
    U=units_of(s)
    if fid=='07_abhidhamma_02':
        PU=units_of(open(os.path.join(PD,f),encoding='utf-8').read())
        # 2026-12-15 확인: T는 465 단락 중간(「(၉) သနိဒဿနဒုက်」 다음)부터 546 끝 직전까지 빠졌고, 그 자리에 뒤쪽(T 12652~12684와 같은 글) 33문단이 잘못 들어가 있음.
        # → T의 그 33문단을 빼고 P의 같은 자리(「(၉) သနိဒဿနဒုက်」 다음 ~ 547 앞 문단 바로 앞) 916문단을 넣는다.
        KP=[key(t) for tg,t in PU]; KT=[key(t) for tg,t in U]
        i9=next(i for i,(tg,t) in enumerate(U) if pnum(t)==465); i9=next(i for i in range(i9,i9+40) if U[i][1].startswith('(၉) သနိဒဿနဒုက်'))+1
        p9=next(i for i,(tg,t) in enumerate(PU) if pnum(t)==465); p9=next(i for i in range(p9,p9+40) if PU[i][1].startswith('(၉) သနိဒဿနဒုက်'))+1
        assert KT[i9-1]==KP[p9-1]
        t47=next(i for i,(tg,t) in enumerate(U) if pnum(t)==547); p47=next(i for i,(tg,t) in enumerate(PU) if pnum(t)==547)
        assert KT[t47-1]==KP[p47-1]  # 547 바로 앞 문단(546 끝)은 T에도 있음
        log['T에서 뺀 잘못 든 문단']=t47-1-i9
        sup=[(tg,t,'pndaza에서 보충') for tg,t in PU[p9:p47-1]]
        U=[(tg,t,'') for tg,t in U[:i9]]+sup+[(tg,t,'') for tg,t in U[t47-1:]]
        log['보충 문단(제목 포함)']=len(sup)
    else: U=[(tg,t,'') for tg,t in U]
    H={1:'',2:'',3:''};n=0
    fx=fix.get(fid,[])
    for tg,t,note in U:
        for wrong,right,why in fx:
            w=wrong.replace(' ',''); r=right.replace(' ','')
            if w not in t.replace(' ',''): continue
            # 다른 글자만 바꿈
            i=0
            while i<min(len(w),len(r)) and w[i]==r[i]: i+=1
            j=0
            while j<min(len(w),len(r))-i and w[-1-j]==r[-1-j]: j+=1
            core_w,core_r=w[i:len(w)-j],r[i:len(r)-j]
            pat=r'\s?'.join(map(re.escape,w))
            m=re.search(pat,t)
            if not m: continue
            seg=m.group(0); 
            # seg 안에서 core 자리 찾기(빈칸 무시): 앞 i글자 뒤
            k=0;cnt=0
            while cnt<i: 
                if seg[k]!=' ': cnt+=1
                k+=1
            k2=k;cnt=0
            while cnt<len(core_w):
                if seg[k2]!=' ': cnt+=1
                k2+=1
            newseg=seg[:k]+core_r+seg[k2:]
            t=t[:m.start()]+newseg+t[m.end():]
            note=(note+'; ' if note else '')+why; fixlog.append((fid,wrong,right,why)); log['고침']+=1
        if tg[0]=='h' and tg!='ph3':
            lv=min(int(tg[1]),3)
            if lv==1: H={1:t,2:'',3:''}
            elif lv==2: H[2]=t;H[3]=''
            else: H[3]=t
            continue
        n+=1
        out.append([ttl,'sayadawtejinda/tipitaka '+fid,str(n),t,note,'mmtr',' · '.join(x for x in (H[1],H[2],H[3]) if x),0,''])
    log['문단']+=0
with open(OUT,'w') as f:
    for u in out: f.write(json.dumps(u,ensure_ascii=False)+'\n')
c=collections.Counter(u[1] for u in out)
print(len(out),sum(len(u[3]) for u in out),dict(log))
# 고침 대조: 판정표 줄 수(같은 책·같은 틀린 꼴) vs 실제 고친 수
want=collections.Counter((b,w.replace(' ','')) for b,L in fix.items() for w,_,_ in L)
got=collections.Counter((b,w.replace(' ','')) for b,w,_,_ in fixlog)
for k in want: 
    if want[k]!=got[k]: print('수 다름',k,want[k],got[k])
json.dump(fixlog,open('fixlog.json','w'),ensure_ascii=False,indent=0)
