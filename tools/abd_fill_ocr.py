#!/usr/bin/env python3
"""삼장사전(data/abd)에서 뜻 대신 「မူရင်းတိပိဋကပါဠိ-မြန်မာအဘိဓာန်၌ ကြည့်ပါ။」(원본을 보라) 안내문만 든 항목(19,045개: 20·21권 대부분, 4권 2·3부, 22권 일부, 16권 일부)을
bthar-mx/tipitaka-abhidhana ocr/<권>/articles.jsonl 의 OCR 글(raw)로 채우고 출처 줄 끝에 「 · bthar-mx OCR — 교정 안 됨, 원본 쪽 이미지 확인 필요」를 붙인다.
대응: 같은 권·같은 색인 쪽(±1)·같은 표제어, 같은 기사는 한 번만. 바뀐 조각과 색인 파일만 다시 쓴다.
실행: python3 -I tools/abd_fill_ocr.py write   (bthar 저장소는 /tmp/abh/r 에 있어야 함)
2026-11-29 결과: 18,207개 채움(기사에 글이 없는 701, 기사를 못 찾은 137은 그대로).
"""
import json,gzip,base64,re,collections,sys
m=json.load(open('data/abd/abd-meta.json'))
S=[json.loads(gzip.decompress(base64.b64decode(open(f'data/abd/abd-s{k}.txt').read()))) for k in range(m['shards'])]
PH=[u for s in S for u in s if u[1]=='satipaṭṭhāna' and '21권' in u[3]][0][2].strip()
def book(vol,part):
    if vol=='4': return '4'+'abc'[int(part)-1] if part else None
    if vol=='14': return {'1':'14','2':'14b','3':'14c'}.get(part) if part else '14'
    return '%02d'%int(vol)
targets=[]
for k,s in enumerate(S):
    for i,u in enumerate(s):
        if u[2].strip()==PH:
            sc=re.search(r'스캔본 (\d+)권(?: (\d)부)? (\d+)쪽',u[3])
            if sc: targets.append((k,i,book(sc.group(1),sc.group(2)),int(sc.group(3))))
books={t[2] for t in targets}; print(sorted(books))
A=collections.defaultdict(list)
for bk in books:
    for l in open(f'/tmp/abh/r/ocr/{bk}/articles.jsonl',encoding='utf8'):
        a=json.loads(l); A[(bk,a.get('index_page'),a['headword'])].append(a)
used=set(); fill={}; notext=0; miss=0
for k,i,bk,pg in targets:
    u=S[k][i]; c=None
    for d in (0,-1,1):
        for a in A.get((bk,pg+d,u[0]),[]):
            if a['id'] not in used: c=a; break
        if c: break
    if not c: miss+=1; continue
    used.add(c['id']); t=(c.get('raw') or '').strip() or (c.get('body') or '').strip()
    if t: fill[(k,i)]=t
    else: notext+=1
print('targets',len(targets),'filled',len(fill),'article without text',notext,'no article',miss)
for (k,i),t in fill.items():
    if S[k][i][1]=='satipaṭṭhāna': print(S[k][i][3], t[:500])
if len(sys.argv)>1 and sys.argv[1]=='write':
    import unicodedata
    def fold(s):
        s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s); return unicodedata.normalize('NFC',s).lower()
    TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
    SUF=' · bthar-mx OCR — 교정 안 됨, 원본 쪽 이미지 확인 필요'
    changed=set(); newtok=collections.defaultdict(set)
    for (k,i),t in fill.items():
        u=S[k][i]; u[2]=t; u[3]=u[3]+SUF; changed.add(k)
        for w in set(TOK.findall(fold(' '.join(x for x in u if isinstance(x,str))))):
            if len(w)>=2: newtok[w].add(k)
    D='data/abd/'
    wr=lambda p,o: open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9)).decode())
    rd=lambda p: json.loads(gzip.decompress(base64.b64decode(open(p).read())))
    for k in changed: wr(D+f'abd-s{k}.txt',S[k])
    pm=m['pmap']; G={}; n=0
    for w,ks in newtok.items():
        p=w[:2]
        if p not in pm: pm[p]=max(pm.values())
        g=pm[p]; G.setdefault(g,None)
        if G[g] is None: G[g]=rd(D+f'abd-i-{g}.txt')
        cur=set(G[g].get(w,[]))
        if not ks<=cur: G[g][w]=sorted(cur|ks); n+=1
    for g,d in G.items(): wr(D+f'abd-i-{g}.txt',d)
    json.dump(m,open(D+'abd-meta.json','w'),ensure_ascii=False)
    print('wrote shards',sorted(changed),'index tokens',n,'index files',sorted(G))
