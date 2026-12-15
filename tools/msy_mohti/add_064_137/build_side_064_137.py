"""곁 사이트에 앙굿따라 모티 1권(064 — pndaza 스님 제공, 두 파일 p064a·p064b로 나눔)과 빳타나 모티 1권(137, msy) 링크를 더한다(2026-12-15).
match2.json(이 두 책 표로만 돌린 것)과 p064.tsv의 인쇄 쪽으로 u[9] = [키, 파일 안 PDF 쪽, 인쇄 쪽, 종류, o]."""
import json,re,base64,gzip,collections,csv,sys
D='/home/claude/pali-glossary/nsy-iapt-site/data/'
def r(p): return json.loads(gzip.decompress(base64.b64decode(open(D+p).read())))
def w(p,o): open(D+p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
SPLIT=344  # p064a = PDF 1~344, p064b = PDF 345~1019
def pp064():
    P={}
    for x in list(csv.reader(open('/home/claude/m/p064.tsv'),delimiter='\t'))[1:]:
        if x[2]: P[int(x[1])]=int(x[2])
    return P
def segs(P,lo,hi,shift):
    out=[];cur=None
    for p in range(lo,hi+1):
        if p not in P: cur=None; continue
        d=(p-shift)-P[p]
        if cur and cur[2]==d and cur[1]==p-shift-1: cur[1]=p-shift
        else: cur=[p-shift,p-shift,d]; out.append(cur)
    return '_'.join(f"{a}-{b}-{'m'+str(-d) if d<0 else d}" for a,b,d in out), out
P=pp064()
OA,SA=segs(P,1,SPLIT,0); OB,SB=segs(P,SPLIT+1,1019,SPLIT)
INFO={
 'm:064a':['msy_mohti_nissaya','p064a','အင်္ဂုတ္တိုရ်ပါဠိတော်နိဿယ ပထမအုပ် (စာချနက်-မိုးထိမူ) — ဧကနိပါတ်·ဒုကနိပါတ်',38524801,OA],
 'm:064b':['msy_mohti_nissaya','p064b','အင်္ဂုတ္တိုရ်ပါဠိတော်နိဿယ ပထမအုပ် (စာချနက်-မိုးထိမူ) — တိကနိပါတ်',77147337,OB],
 'm:137':['msy_mohti_nissaya','p137','ပဋ္ဌာန်းပါဠိတော်နိသျ ပထမတွဲ (မိုးထိ)',26303683,'1-632-0'],
}
AU={'m:064a':'모티 사야도 아신 자가라 (Ashin Jāgara) — 이 권 표제지·끝맺음에서 확인','m:064b':'모티 사야도 아신 자가라 (Ashin Jāgara) — 이 권 표제지·끝맺음에서 확인',
    'm:137':'모티 사야도 아신 자가라 (Ashin Jāgara) (추정 — 같은 모티 판 다른 권의 표제지·끝맺음 근거)'}
if __name__=='__main__':
    scan=r('n-scan.txt')
    for k,v in INFO.items(): scan['nsy'][k]=v[:4]; scan['A'][k]=AU[k]
    w('n-scan.txt',scan)
    m=json.load(open('/home/claude/m/side/match2.json'))
    by=collections.defaultdict(dict)
    for key,(book,pdf,pp,meth,kk) in m.items():
        s,i=map(int,key.split(',')); by[s][i]=(book,pdf,meth)
    st=collections.Counter()
    for s,U in by.items():
        S=r(f'n-s{s}.txt')
        for i,(book,pdf,meth) in U.items():
            if book=='p064':
                k='m:064a' if pdf<=SPLIT else 'm:064b'; p2=pdf if pdf<=SPLIT else pdf-SPLIT
                ppr=P.get(pdf,0); kind=1
            else:
                k='m:137'; p2=pdf; ppr=pdf; kind=3 if meth in('어림(앞뒤 쪽 사이)','사이') else 0
            v=[k,p2,ppr,kind,INFO[k][4]]
            u=S[i]
            if len(u)==9: u.append(v); st['new']+=1
            else: st['replace' if u[9] else 'fill']+=1; u[9]=v
            st[k]+=1
        w(f'n-s{s}.txt',S)
    print(st,sorted(by)); print(OA); print(OB)
