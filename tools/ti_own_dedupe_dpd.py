# 자체 추출 최종 목록에서 DPD와 겹치는 줄 빼기: ① 같은 단락·같은 표제 ② 같은 단락·같은 자리 ③ 같은 책(DPD 위치 글의 책 이름)에서 같은 자리에서 시작
# ④ 같은 책·같은 표제(줄기)·DPD 글에 우리 풀이 첫머리가 들어 있음 ⑤ 같은 책·DPD 굵은 글씨 첫머리 60자 안에 우리 풀이 첫머리
import json,re,unicodedata,collections,sys
def aF(t): return re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c)))
def tiK(t):
    k=aF(t);k=re.sub(r'(n?ti)$','',k) if len(k)>5 else k
    return re.sub(r'[mn]$','',k)
def st(t):
    k=tiK(t);return k[:-1] if len(k)>3 else k
D=sys.argv[5].rstrip('/')+'/' if len(sys.argv)>5 else 'data/'
books=json.load(open(D+'vri/vri-books.json'))['books']
BN=collections.defaultdict(list)
for i,b in enumerate(books): BN[aF(b['b'])].append(i)
BNAME={i:aF(b['b']) for i,b in enumerate(books)}
R=json.load(open(sys.argv[1]));loc=json.load(open(sys.argv[2]))
GK=set();GP=set();BS=collections.defaultdict(list);BP=set();BST=collections.defaultdict(list)
for i,r in enumerate(R):
    s0=aF(r['text'][r['start']:]);t=aF(r['text'])
    g=loc.get(str(i))
    if g is not None: g=int(g);GK.add((g,tiK(r['hw'])));GP.add((g,s0[:22]))
    names=[aF(p) for p in r['loc'].split(',')]
    nm=[n for n in names if n in BN] or (['vinayavinicchayo'] if 'vinayavinicchay' in aF(r['loc']) else [])
    for n in nm:
        BS[(n,st(r['hw']))].append(t);BP.add((n,s0[:22]));BST[n].append(s0[:60])
O=json.load(open(sys.argv[3]))
keep=[];why=collections.Counter();drop=[]
for r in O:
    g=int(r[10]);s=aF(r[2]);n=aF(r[4])
    w=None
    if (g,tiK(r[0])) in GK or (g,tiK(r[1])) in GK: w='같은 단락·같은 표제'
    elif (g,s[:22]) in GP: w='같은 단락·같은 자리'
    elif (n,s[:22]) in BP: w='같은 책·같은 자리'
    elif any(s[:30] in t for t in BS.get((n,st(r[0])),[])+BS.get((n,st(r[1])),[])): w='같은 책·같은 표제·같은 글'
    elif len(s)>=25 and any(s[:25] in x for x in BST.get(n,[])): w='같은 책·DPD 굵은 글씨 안'
    if w: why[w]+=1;drop.append(r+[w])
    else: keep.append(r)
print(len(O),'남음',len(keep),dict(why))
json.dump(keep,open(sys.argv[4],'w'),ensure_ascii=False);json.dump(drop,open(sys.argv[4]+'.drop','w'),ensure_ascii=False)
