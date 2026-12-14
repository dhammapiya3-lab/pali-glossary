#!/usr/bin/env python3
"""IAPT Digital Nissaya 입력본 가운데 우리 닛사야 텍스트 DB(data/nsy/nsy-s*.txt)에 없는 글을 문단 자료로 만든다.

판 고르기(2026-12-14 지침 「같은 입력에서 나온 판은 더 최근 판을 기준으로」):
  NsyUni 파일마다 palimyanmarpitaka 기본본이 같은 입력이면(IAPT reports/bio_vs_pmp.tsv 1위가 pmp이고 NsyUni⊂pmp > 0.8)
  그 기본본(palimyanmarpitaka/raw/<id>.html, 나중에 손본 판)을 쓰고, 아니면 NsyUni 글을 쓴다.
문단 거르기: 문단 글(미얀마 글자만, ါ→ာ·်·္ 무시)의 24글자 조각 가운데 해시가 3의 배수인 것이
  지금 DB에 있는 비율을 센다. 책 전체 비율이 37% 이상이면(같은 판이 DB에 있음) 문단 20% 넘게, 아니면 40% 넘게 있을 때 「이미 있음」으로 뺀다
  (다른 판의 같은 원전 닛사야는 빠알리·흔한 풀이가 같아 10~40% 겹치므로).
실행: python3 -I tools/nsy_iapt_units.py <IAPT 저장소> <우리 저장소> <출력.jsonl>
출력 한 줄 = [원전 이름, 출처 표시, 문단 순번, 본문(빠알리 = 풀이 / …), 로마자 빠알리, "iapt", 제목, 원문 쪽, 원전 id]
"""
import sys,os,re,json,csv,html,gzip,base64,unicodedata
IAPT,OURS,OUT=sys.argv[1:4]
sys.path.insert(0,os.path.join(OURS,'tools')); from my2roman import conv
MY2={ord(a):str(i) for i,a in enumerate('၀၁၂၃၄၅၆၇၈၉')}
def norm(s):
    s=re.sub('[^က-၉၌-႟]','',s)
    return s.replace('ါ','ာ').replace('်','').replace('္','')
K=24
def shs(t):
    for i in range(len(t)-K+1):
        h=hash(t[i:i+K])
        if h%3==0: yield h
# 1) 지금 DB 조각
meta=json.load(open(f'{OURS}/data/nsy/nsy-meta.json'))
DB=set()
for k in range(meta['shards']):
    for u in json.loads(gzip.decompress(base64.b64decode(open(f'{OURS}/data/nsy/nsy-s{k}.txt').read()))):
        DB.update(shs(norm(u[3])))
print('DB 조각',len(DB),file=sys.stderr)
# 2) 판 고르기
R=f'{IAPT}/reports/'
cat={r['id']:r for r in csv.DictReader(open(R+'palimyanmarpitaka_catalog.tsv'),delimiter='\t')}
best={}
for r in csv.DictReader(open(R+'bio_vs_pmp.tsv'),delimiter='\t'):
    if r['名次']=='1': best[r['bio']]=r
def clean(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFC',s)).strip()
def pairs_text(P): return ' / '.join((f'{p} = {m}' if p else m) for p,m in P)
def roman(P): return ' '.join(conv(p) for p,_ in P if p)
MAXP=60
def emit(out,title,src,head,page,P,oid,stat):
    for j in range(0,len(P),MAXP):
        Q=P[j:j+MAXP]; t=pairs_text(Q)
        if len(norm(t))<20: continue
        hs=list(shs(norm(t))); hit=sum(h in DB for h in hs)
        stat['all']+=1; stat['h']+=hit; stat['c']+=len(hs)
        out.append(([title,src,'',t,roman(Q),'iapt',head,page or 0,oid],hit/len(hs) if hs else 0))
def finish(C,stat):
    """책 전체가 DB와 37% 넘게 겹치면(같은 판이 DB에 있음) 문단 기준 20%, 아니면 40%."""
    br=stat['h']/stat['c'] if stat['c'] else 0; th=0.2 if br>=0.37 else 0.4
    out=[]
    for u,r in C:
        if r>th: stat['dup']+=1; continue
        stat['n']+=1; u[2]=str(stat['n']); out.append(u)
    stat['book']=round(br,3); stat['th']=th
    return out
def from_pmp(fid,title,src):
    s=open(f'{IAPT}/palimyanmarpitaka/raw/{fid}.html',encoding='utf-8').read()
    b=s.find('<body')
    if b>=0: s=s[b:]
    out=[];stat={'all':0,'dup':0,'n':0,'h':0,'c':0};head='';page=0
    for m in re.finditer(r'<(h[1-6]|p)[^>]*>(.*?)</\1>',s,re.S):
        tag,body=m.group(1),m.group(2)
        if tag!='p': head=clean(html.unescape(re.sub('<[^>]+>','',body)));continue
        pg=re.findall(r'\[စာမျက်နှာ-([၀-၉0-9]+)\]',body)
        P=[];last=None
        for x in re.split(r'(<b>.*?</b>)',body):
            if x.startswith('<b>'): last=clean(html.unescape(re.sub('<[^>]+>','',x)));continue
            x=clean(html.unescape(re.sub('<[^>]+>','',x)))
            x=re.sub(r'\[စာမျက်နှာ-[၀-၉0-9]+\]','',x).strip()
            x=re.sub(r'^[၊,]\s*','',x).strip()
            if last is not None: P.append((last,x.rstrip('။').strip())); last=None
            elif x: P.append(('',x))
        if last is not None: P.append((last,''))
        if pg and not P: page=int(pg[0].translate(MY2)); continue
        emit(out,title,src,head,page,P,fid.split('_sheet')[0],stat)
        if pg: page=int(pg[-1].translate(MY2))
    return finish(out,stat),stat
def from_nsyuni(f,title,src,oid):
    out=[];stat={'all':0,'dup':0,'n':0,'h':0,'c':0};head='';page=0
    for line in open(f'{IAPT}/bio/NsyUni/{f}.txt',encoding='utf-8'):
        line=clean(line)
        if not line or line=='%': continue
        if '~' not in line: head=line[:120]; continue
        m=re.findall(r'\(နှာ-([၀-၉0-9]+)\)',line)
        line=re.sub(r'\(နှာ-[၀-၉0-9]+\)\s*','',line)
        P=[]
        for seg in re.split(r'(?<=၊)\s+|(?<=။)\s+',line):
            if '~' in seg:
                a,b=seg.split('~',1); P.append((a.strip(),b.strip().rstrip('၊။').strip()))
            elif seg.strip(): P.append(('',seg.strip().rstrip('၊')))
        if m: page=int(m[0].translate(MY2))
        emit(out,title,src,head,page,P,oid,stat)
    return finish(out,stat),stat
ALL=[];done=set();rep=[]
for f in sorted(x[:3] for x in os.listdir(f'{IAPT}/bio/NsyUni')):
    b=best.get(f); t=(b or {}).get('目标','')
    if t.startswith('pmp/') and float(b['bio⊂目标'])>0.8:
        fid=t[4:]
        if fid in done: rep.append((f,'pmp(겹침)',fid,0,0,0,'','')); continue
        done.add(fid); c=cat.get(fid,{})
        U,st=from_pmp(fid,c.get('题名',''),f'IAPT palimyanmarpitaka {fid} (= NsyUni {f})')
        rep.append((f,'pmp',fid,st['all'],st['dup'],st['n'],st['book'],st['th']))
    else:
        oid=t[4:].split('_sheet')[0] if t.startswith('pmp/') else ''
        c=cat.get(oid,{})
        U,st=from_nsyuni(f,c.get('题名','') or 'NsyUni '+f,f'IAPT NsyUni {f}',oid)
        rep.append((f,'NsyUni',oid,st['all'],st['dup'],st['n'],st['book'],st['th']))
    ALL+=U
    print(*rep[-1],file=sys.stderr)
with open(OUT,'w') as o:
    for u in ALL: o.write(json.dumps(u,ensure_ascii=False)+'\n')
with open(OUT+'.report.tsv','w') as o:
    o.write('NsyUni\t쓴 판\t파일·원전 id\t문단 수\tDB에 이미 있음\t더함\t책 겹침\t문단 기준\n')
    for r in rep: o.write('\t'.join(map(str,r))+'\n')
print(len(ALL),'units',file=sys.stderr)
