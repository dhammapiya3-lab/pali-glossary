import re,csv,glob,json,sys,bisect,collections,os,html,unicodedata
sys.path.insert(0,'<pali-glossary-work>/nsy-msy-pages/도구')
from marktable import plain
from lib import shards
exec(open('match.py').read().split('# side unit -> candidate inputs')[0].split("TXT={}")[1].join(['TXT={}\n','']) if False else '')
T='<pali-glossary-work>/nsy-msy-pages/표/'
KEEP=re.compile('[က-ဿ၌-႟]')
def normmap(t):
    out=[];idx=[]
    for i,ch in enumerate(t):
        if not KEEP.match(ch) or ch in '်္': continue
        out.append('ာ' if ch=='ါ' else ch); idx.append(i)
    return ''.join(out),idx
def norm(s):
    s=re.sub('[^က-ဿ၌-႟]','',s); return s.replace('ါ','ာ').replace('်','').replace('္','')
def src(key):
    k,v=key.split(':'); return '/home/claude/src_iapt/'+('raw/'+v+'.html' if k=='pmp' else 'nsy/'+v+'.txt')
ROWS=collections.defaultdict(list)
for f in sorted(glob.glob(T+'p*.tsv')):
    for r in list(csv.reader(open(f),delimiter='\t'))[1:]:
        if r[5]=='' or r[6]=='': continue
        ROWS[r[4]].append((int(r[5]),int(r[6]),r[0],int(r[1]),int(r[2]) if r[2] else 0,r[3]))
for k in ROWS: ROWS[k].sort()
TXT={}
def loadsrc(k):
    if k not in TXT:
        p=src(k)
        if not os.path.exists(p): return None
        TXT[k]=normmap(plain(open(p,encoding='utf-8').read()))
    return TXT[k]
AN={}
def anchors(a,b):
    if (a,b) in AN: return AN[(a,b)]
    A=loadsrc(a)[0]; B=loadsrc(b)[0]; P=[]
    for i in range(0,len(A)-30,100):
        pr=A[i:i+30]; p=B.find(pr)
        if p<0 or B.find(pr,p+1)>=0: continue
        P.append((i,p))
    tails=[];tid=[];prev=[-1]*len(P)
    for n,(x,y) in enumerate(P):
        j=bisect.bisect_left(tails,y)
        if j==len(tails): tails.append(y); tid.append(n)
        else: tails[j]=y; tid[j]=n
        prev[n]=tid[j-1] if j>0 else -1
    seq=[];n=tid[-1] if tid else -1
    while n>=0: seq.append(P[n]); n=prev[n]
    seq.reverse(); AN[(a,b)]=([x for x,_ in seq],[y for _,y in seq]); return AN[(a,b)]
def mapto(a,b,p):  # normed index
    xs,ys=anchors(a,b)
    j=bisect.bisect_right(xs,p)-1
    if j<0 or p-xs[j]>4000: return None
    return ys[j]+(p-xs[j])
# ---- regenerate units with plain positions (same rules as tools/nsy_iapt_units.py)
def clean(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s)).strip()
def pairs_text(P): return ' / '.join((f'{p} = {m}' if p else m) for p,m in P)
MAXP=60
def gen_pmp(fid):
    full=open(src('pmp:'+fid),encoding='utf-8').read()
    b=full.find('<body'); b=max(b,0); s=full[b:]
    out=[]; ppos=len(plain(full[:b])); last_off=0
    for m in re.finditer(r'<(h[1-6]|p)[^>]*>(.*?)</\1>',s,re.S):
        ppos+=len(plain(s[last_off:m.start()])); last_off=m.start()
        tag,body=m.group(1),m.group(2)
        if tag!='p': continue
        P=[];last=None
        for x in re.split(r'(<b>.*?</b>)',body):
            if x.startswith('<b>'): last=clean(html.unescape(re.sub('<[^>]+>','',x)));continue
            x=clean(html.unescape(re.sub('<[^>]+>','',x)))
            x=re.sub(r'\[စာမျက်နှာ-[၀-၉0-9]+\]','',x).strip()
            x=re.sub(r'^[၊,]\s*','',x).strip()
            if last is not None: P.append((last,x.rstrip('။').strip())); last=None
            elif x: P.append(('',x))
        if last is not None: P.append((last,''))
        for j in range(0,len(P),MAXP):
            t=pairs_text(P[j:j+MAXP])
            if len(norm(t))<20: continue
            out.append((t,ppos,j))
    return out
def gen_nsy(n):
    full=open(src('nsyuni:'+n),encoding='utf-8').read()
    out=[];pos=0
    for raw in full.splitlines(keepends=True):
        here=pos; pos+=len(plain(raw))
        line=clean(raw)
        if not line or line=='%' or '~' not in line: continue
        line=re.sub(r'\(နှာ-[၀-၉0-9]+\)\s*','',line)
        P=[]
        for seg in re.split(r'(?<=၊)\s+|(?<=။)\s+',line):
            if '~' in seg:
                a,b=seg.split('~',1); P.append((a.strip(),b.strip().rstrip('၊။').strip()))
            elif seg.strip(): P.append(('',seg.strip().rstrip('၊')))
        for j in range(0,len(P),MAXP):
            t=pairs_text(P[j:j+MAXP])
            if len(norm(t))<20: continue
            out.append((t,here,j))
    return out
def unitkey(u):
    m=re.match(r'IAPT palimyanmarpitaka (\S+) \(= NsyUni (\d{3})\)$',u[1])
    if m: return 'pmp:'+m.group(1),'nsyuni:'+m.group(2)
    m=re.match(r'IAPT NsyUni (\d{3})$',u[1])
    if m: return 'nsyuni:'+m.group(1),'pmp:'+str(u[8])
    return None
MISS=collections.Counter()
side=collections.defaultdict(list)
for s,L in shards():
    for i,u in enumerate(L):
        if len(u)<9: continue
        k=unitkey(u)
        if not k: continue
        if not (k[0] in ROWS or k[1] in ROWS): continue
        if not os.path.exists(src(k[0])):
            MISS[k[0]]+=1; continue
        side[k].append((int(u[2]),s,i,u[3]))
res={};stat=collections.Counter();bad=collections.Counter()
for (k,k2),S in side.items():
    S.sort()
    G=gen_pmp(k[4:]) if k.startswith('pmp:') else gen_nsy(k[7:])
    T0,IDX=loadsrc(k)
    g=0
    for no,s,i,text in S:
        while g<len(G) and G[g][0]!=text: g+=1
        if g>=len(G): stat['nogen']+=1; bad[k]+=1; g=0; continue
        t,ppos,j=G[g]; g+=1
        # first-pair position inside paragraph: search normed text start from paragraph start
        ni=bisect.bisect_left(IDX,ppos)
        q=norm(text)[:24]; p=T0.find(q,ni)
        if p<0 or p-ni>20000: p=ni
        hit=None
        for kk in (k,k2):
            if kk not in ROWS: continue
            pn=p if kk==k else mapto(k,kk,p)
            if pn is None or not loadsrc(kk): continue
            pos=loadsrc(kk)[1][min(pn,len(loadsrc(kk)[1])-1)]
            R=ROWS[kk]; jj=bisect.bisect_right(R,(pos,10**12))-1
            if jj>=0 and R[jj][0]<=pos<R[jj][1]: hit=(kk,jj,0); break
            if jj>=0 and jj+1<len(R) and R[jj+1][2]==R[jj][2] and R[jj][1]<=pos<R[jj+1][0] and pos-R[jj][0]<8000: hit=(kk,jj,1); break
        if not hit: stat['gap']+=1; bad[k]+=1; continue
        kk,jj,btw=hit; a,b,book,pdf,pp,meth=ROWS[kk][jj]
        if btw: meth='사이'
        res[f'{s},{i}']=(book,pdf,pp,meth,kk); stat[meth]+=1
print(stat,len(res)); print("missing",MISS)
for k,v in bad.most_common(20): print(v,k,len(side[[x for x in side if x[0]==k][0]]))
json.dump(res,open('match2.json','w'),ensure_ascii=False)
