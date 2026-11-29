#!/usr/bin/env python3
"""DPR(Digital Pāli Reader)의 주석서·복주석서 용어 찾기 목록(attlist.js·tiklist.js)을
이 사이트의 VRI 원문 단락에 연결해 data/atf/ 를 만든다.

준비:
  git clone --depth 1 https://github.com/digitalpalireader/digitalpalireader.git /tmp/dpr/r
  (필요한 것: _dprhtml/js/attlist.js, _dprhtml/js/tiklist.js, tipitaka/my/*.xml — CC BY-NC-SA 4.0)
실행:
  python3 -I tools/atf_build.py /tmp/dpr/r data
순서:
  1) 목록의 위치(책^h0^h1^h2^h3^h4^단락)를 DPR 원문 XML 단락 글로 바꾼다(DPR dict_xml.js getAtthXML과 같은 방식).
  2) 그 글을 이 사이트 VRI 원문 단락(data/vri/vri-s*.txt)과 글자 대조로 연결한다
     (구별부호·문장부호·대소문자 무시, 앞 50자 → 30자 → 가운데 30자 → 20자 순).
  3) [[표제, [주석서 단락 순번…], [복주석서 단락 순번…]], …] 를 표제 첫 글자별로 gzip+base64 해서 atf-<글자>.txt 로 쓴다.
     단락 순번 = VRI 조각 파일을 차례로 이어 붙인 전체 순번(vri-meta.json counts 누적).
2026-11-29 결과: 목록의 위치 201,121곳(서로 다른 단락 위치 46,105개) → DPR 원문 단락 46,101개 → 이 사이트 원문 단락에 46,095개 연결, 표제 119,960개.
"""
import re,sys,json,gzip,base64,glob,bisect,collections,unicodedata,os
import xml.etree.ElementTree as ET
R=sys.argv[1].rstrip('/')+'/'; D=sys.argv[2].rstrip('/')+'/'
def fold(t):
    t=unicodedata.normalize('NFD',t); t=''.join(c for c in t if not unicodedata.combining(c))
    return re.sub(r'[^a-z]','',t.lower())
# --- 우리 VRI 원문
meta=json.load(open(D+'vri/vri-meta.json')); books=json.load(open(D+'vri/vri-books.json'))['books']
units=[]
for s in range(meta['shards']):
    units+=json.loads(gzip.decompress(base64.b64decode(open(D+f'vri/vri-s{s}.txt').read())))
# --- DPR 목록
def items(f):
    s=open(R+f,encoding='utf8').read()
    return [i for i in re.findall(r"'((?:[^'\\]|\\.)*)'",s) if '#' in i]
need=collections.defaultdict(set); lists={}
for typ,f in (('a','_dprhtml/js/attlist.js'),('t','_dprhtml/js/tiklist.js')):
    L=[]
    for x in items(f):
        p=x.split('#'); locs=[]
        for q in p[1:]:
            a=q.split('^'); nums=tuple(int(v) for v in a[1:8])
            fn=f'{a[0]}{nums[0]+1}{typ}.xml'; locs.append((fn,nums[1:])); need[fn].add(nums[1:])
        L.append((p[0],locs))
    lists[typ]=L
def clean(t):
    t=t[4:] if t.startswith('[') else t
    t=re.sub(r'\^a\^.*?\^ea\^','',t); t=re.sub(r'\^[a-z]+\^','',t)
    return re.sub(r'\s+',' ',t).strip()
paras={}
for fn,locs in need.items():
    H0=list(ET.parse(R+'tipitaka/my/'+fn).getroot().iter('h0'))
    for m,v,g,s_,sec,pa in locs:
        try:
            h1=list(H0[m].iter('h1'))[v]; h2=list(h1.iter('h2'))[g]; h3=list(h2.iter('h3'))[s_]; h4=list(h3.iter('h4'))[sec]
            paras[(fn,(m,v,g,s_,sec,pa))]=clean(''.join(list(h4.iter('p'))[pa].itertext()))
        except Exception: pass
# --- 연결
okb={i for i,b in enumerate(books) if b['cat'] in ('주석서','복주석서')}
cat={b:[] for b in okb}; offs={b:[] for b in okb}; ids={b:[] for b in okb}; pos=collections.Counter()
for gi,u in enumerate(units):
    b=u[0]
    if b not in okb: continue
    offs[b].append(pos[b]); ids[b].append(gi); f=fold(u[5])+'|'; cat[b].append(f); pos[b]+=len(f)
for b in okb: cat[b]=''.join(cat[b])
byfile=collections.defaultdict(list)
for k,t in paras.items(): byfile[k[0]].append((k,fold(t)))
mp={}
for fn,L in byfile.items():
    cnt=collections.Counter()
    for _,f in L[::max(1,len(L)//25)]:
        if len(f[:40])<15: continue
        for b in okb:
            if f[:40] in cat[b]: cnt[b]+=1
    cand=[b for b,_ in cnt.most_common(6)]
    for k,f in L:
        for klen,st in ((50,0),(30,0),(30,len(f)//2),(20,0)):
            key=f[st:st+klen]
            if len(key)<12: continue
            hit=None
            for b in cand:
                p=cat[b].find(key)
                if p>=0: hit=ids[b][bisect.bisect_right(offs[b],p)-1]; break
            if hit is not None: mp[k]=hit; break
# --- 쓰기
E=collections.OrderedDict()
for ti,typ in enumerate(('a','t')):
    for w,locs in lists[typ]:
        e=E.setdefault(w,[w,[],[]])
        for l in locs:
            g=mp.get(l)
            if g is not None and g not in e[1+ti]: e[1+ti].append(g)
groups=collections.defaultdict(list)
for w,e in E.items():
    if e[1] or e[2]: groups[fold(w)[:1] or '_'].append(e)
out=D+'atf/'; os.makedirs(out,exist_ok=True)
for k,L in groups.items():
    L.sort(key=lambda e:fold(e[0]))
    open(f'{out}atf-{k}.txt','w').write(base64.b64encode(gzip.compress(json.dumps(L,ensure_ascii=False,separators=(',',':')).encode(),9)).decode())
idx={'src':'Digital Pāli Reader (DPR) Aṭṭhakathā/Ṭīkā Term Finder lists (attlist.js, tiklist.js), github.com/digitalpalireader/digitalpalireader, CC BY-NC-SA 4.0','files':sorted(groups),'terms':sum(len(v) for v in groups.values()),'locs':sum(len(e[1])+len(e[2]) for v in groups.values() for e in v)}
json.dump(idx,open(out+'atf-meta.json','w'),ensure_ascii=False)
print(idx['terms'],'terms',idx['locs'],'locs; paragraphs',len(paras),'linked',len(mp))
