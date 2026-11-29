#!/usr/bin/env python3
"""6차 결집본(CST) 굵은 글씨 정의(CST Bold Definitions) → data/bold/

DPD(Digital Pāḷi Dictionary, github.com/digitalpalidictionary/dpd-db, CC BY-NC-SA 4.0)의
「CST Bold Definitions」과 같은 생각으로, CST 로마자 XML의 굵은 글씨(<hi rend="bold">) 가운데
다른 낱말의 정의(풀이)로 쓰인 것을 뽑아 우리 VRI 원문 단락에 연결한다.
DPD 코드를 실행하지 않고, 그 규칙(db/bold_definitions/extract_bold_definitions.py)을 따라 새로 쓴 것:
  - <pb>, <note>를 지우고, <hi rend="paranum|dot">은 풀어 글로 둔다.
  - 굵은 글씨 안에 「. 」가 있으면 문장마다 나눈다.
  - 굵은 글씨 뒤(같은 문장 끝까지)가 「ti.」「nti.」「'ti.」「.」 같은 끝말뿐이고 그 문장에 굵은 글씨가 하나뿐이면
    정의가 아니라 보고 뺀다(DPD의 useless_endings 규칙).
  - 굵은 글씨가 문장 전체와 같으면(제목·인용 등) 뺀다.
  - 제목 줄(rend=nikaya/book/chapter/title/subhead 등)은 보지 않는다.
연결: XML 단락과 우리 VRI 조각(data/vri)을 같은 책 안에서 차례대로, 단락 앞 글자로 맞춘다.
실행: python3 -I tools/bold_build.py <CST romn XML 폴더> data
결과: data/bold/bold-<첫 글자>.txt = gzip+base64 JSON [[표제(굵은 글씨, 소문자), [VRI 단락 전체 순번…]], …]
      data/bold/bold-meta.json
"""
import re,sys,json,gzip,base64,os,collections,unicodedata
from lxml import etree
R=sys.argv[1].rstrip('/')+'/'; D=sys.argv[2].rstrip('/')+'/'
HEAD={'nikaya','book','chapter','title','subhead','subsubhead','centre','hangnum','head'}
USELESS={'ti.',"'ti.",'nti.',"'nti.","' nti.",'.','ti','nti',''}
def fold(t):
    t=unicodedata.normalize('NFD',t.lower());t=''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z]','',t)
def clean_hw(t):
    t=t.replace('’',"'").replace('‘',"'").strip()
    t=re.sub(r"^['\"\s]+|['\"\s,.;:–\-]+$",'',t)
    t=re.sub(r'\s+',' ',t)
    return t.lower()
meta=json.load(open(D+'vri/vri-meta.json'));books=json.load(open(D+'vri/vri-books.json'))['books']
units=[]
for s in range(meta['shards']):
    units+=json.loads(gzip.decompress(base64.b64decode(open(D+f'vri/vri-s{s}.txt').read())))
byf=collections.defaultdict(list)
for g,u in enumerate(units): byf[books[u[0]]['f']].append(g)
def ukey(t):
    t=re.sub(r'^\s*[\d\-–.,()\s]+','',t)
    return fold(t)[:30]
OUT=collections.defaultdict(set);stat=collections.Counter()
for fn in sorted(byf):
    path=R+fn
    if not os.path.exists(path): stat['nofile']+=1;continue
    x=etree.parse(path,etree.XMLParser(recover=True,huge_tree=True))
    for t in list(x.iter('pb','note')):
        tail=t.tail;p=t.getparent()
        if p is None: continue
        prev=t.getprevious()
        if tail:
            if prev is not None: prev.tail=(prev.tail or '')+tail
            else: p.text=(p.text or '')+tail
        p.remove(t)
    G=byf[fn];ukeys=[ukey(units[g][5]) for g in G];ptr=0
    for p in x.iter('p'):
        if (p.get('rend') or '') in HEAD: continue
        text=re.sub(r'\s+',' ',''.join(p.itertext())).strip()
        if not text: continue
        k=ukey(text);gid=None
        for j in range(ptr,min(ptr+8,len(G))):
            if k and (ukeys[j].startswith(k[:20]) or k.startswith(ukeys[j][:20])) and ukeys[j]:
                gid=G[j];ptr=j+1;break
        if gid is None: stat['p_unmatched']+=1;continue
        stat['p_matched']+=1
        # 굵은 글씨와 그 뒤 글을 문장 단위로 살핌
        segs=[]  # (bold?, text)
        def walk(e):
            if e.tag=='hi' and e.get('rend')=='bold':
                segs.append((True,''.join(e.itertext())))
            elif e.tag=='hi' and e.get('rend') in ('paranum','dot'):
                segs.append((False,''.join(e.itertext())))
            elif e is not p:
                segs.append((False,''.join(e.itertext())))
            else:
                if e.text: segs.append((False,e.text))
                for c in e:
                    walk(c)
                    if c.tail: segs.append((False,c.tail))
        walk(p)
        # 굵은 글씨 안의 여러 문장 나누기
        S=[]
        for b,t in segs:
            if b and '.' in t[:-1]:
                parts=[q.strip() for q in t.split('. ') if q.strip()]
                if len(parts)>1:
                    for i,q in enumerate(parts):
                        S.append((True,q+('.' if i<len(parts)-1 or t.strip().endswith('.') else '')))
                        if i<len(parts)-1: S.append((False,' '))
                    continue
            S.append((b,t))
        for i,(b,t) in enumerate(S):
            if not b: continue
            stat['bold']+=1
            hw=clean_hw(t)
            if len(fold(hw))<2: stat['short']+=1;continue
            # 같은 문장 끝까지의 뒤 글, 그 사이 다른 굵은 글씨 수
            after='';nb=0
            for b2,t2 in S[i+1:]:
                if b2: nb+=1;after+=t2;continue
                m=re.search(r'[.;?!]',t2)
                if m: after+=t2[:m.end()];break
                after+=t2
            rest=re.sub(r"[’‘'\s]",'',after)
            if nb==0 and (rest in {r.replace("'",'').replace(' ','') for r in USELESS}):
                stat['useless']+=1;continue
            OUT[hw].add(gid)
files=collections.defaultdict(list)
for hw,ids in OUT.items():
    f=fold(hw)[:1] or '_'
    files[f].append([hw,sorted(ids)])
os.makedirs(D+'bold',exist_ok=True)
for f,L in files.items():
    L.sort()
    open(D+f'bold/bold-{f}.txt','w').write(base64.b64encode(gzip.compress(json.dumps(L,ensure_ascii=False,separators=(',',':')).encode(),9)).decode())
json.dump({'src':'CST Bold Definitions — 6차 결집본(CST) 로마자 XML의 굵은 글씨 정의, 뽑는 규칙은 Digital Pāḷi Dictionary(DPD, github.com/digitalpalidictionary/dpd-db, CC BY-NC-SA 4.0)를 따름',
  'files':sorted(files),'terms':len(OUT),'locs':sum(len(v) for v in OUT.values()),'stat':stat},open(D+'bold/bold-meta.json','w'),ensure_ascii=False)
print(dict(stat),'terms',len(OUT),'locs',sum(len(v) for v in OUT.values()))
