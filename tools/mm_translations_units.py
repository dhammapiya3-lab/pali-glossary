#!/usr/bin/env python3
# 실행: python3 -I tools/mm_translations_units.py <sayadawtejinda/tipitaka data 폴더(32f8c31)> <출력.jsonl> — 곁 사이트 붙이기: 작업 저장소 mm-translations/add_tr2.py (새 조각 n-s118~128, 색인 n-i-48, pmap2 값은 목록)
"""sayadawtejinda/tipitaka data/08_dhammapada_0N·08_jataka_0N.html (미얀마어 번역, 닛사야 아님) → 곁 사이트 문단.
한 줄 = [책 이름(로마자), 출처 키, 문단 순번, 본문, '', 'mmtr', 제목(h1 · h2 · h3/h4), 0, '']"""
import re,json,sys,html,unicodedata
SRC,OUT=sys.argv[1:3]
IDS=['08_dhammapada_01','08_dhammapada_02']+[f'08_jataka_0{i}' for i in range(1,8)]
NAME={'08_dhammapada_01':'Dhammapada-aṭṭhakathā 1 (မြန်မာပြန်)','08_dhammapada_02':'Dhammapada-aṭṭhakathā 2 (မြန်မာပြန်)'}
for i in range(1,8): NAME[f'08_jataka_0{i}']=f'Jātaka-aṭṭhakathā {i} (မြန်မာပြန်)'
BL=re.compile(r'<(h[1-4]|p|li|dt)\b[^>]*>(.*?)</\1>',re.S)
out=[]
for fid in IDS:
    s=open(f'{SRC}/{fid}.html',encoding='utf-8').read()
    s=unicodedata.normalize('NFC',s).replace('\xa0',' ')
    # dd 안에 p가 없으면 p로 감싼다
    s=re.sub(r'<dd>((?:(?!<p\b|</dd>).)*?)</dd>',lambda m:'<p>'+m.group(1)+'</p>',s,flags=re.S)
    H={1:'',2:'',3:''};n=0;note=False;pos=0
    for m in BL.finditer(s):
        gap=re.sub(r'<[^>]+>','',s[pos:m.start()]).strip(); pos=m.end()
        if re.search(r'(^|\n)\s*---\s*($|\n)',s[pos-len(m.group(0))-200 if False else max(0,m.start()-12):m.start()]): pass
        tag,body=m.group(1),m.group(2)
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<br\s*/?>',' / ',re.sub(r'<(?!br)[^>]+>','',body)))).strip(' /')
        if not t: continue
        if tag[0]=='h':
            lv=min(int(tag[1]),3)
            if lv==1: H={1:t,2:'',3:''}
            elif lv==2: H[2]=t;H[3]=''
            else: H[3]=t
            continue
        n+=1
        out.append([NAME[fid],'sayadawtejinda/tipitaka '+fid,str(n),t,'','mmtr',' · '.join(x for x in (H[1],H[2],H[3]) if x),0,''])
with open(OUT,'w') as f:
    for u in out: f.write(json.dumps(u,ensure_ascii=False)+'\n')
import collections
c=collections.Counter(u[1] for u in out); print(len(out),c,sum(len(u[3]) for u in out))
