import pymupdf as fitz, json, re, sys
sys.path.insert(0,'.')
from wininnwa import conv
d=fitz.open('pdf/a081.pdf')
ZG='Zawgyi-One'; WIN={'WinKalaw','W19ArtHouseWin','W24ArtHouse','WinInnwa'}
pages=[]
for pi,p in enumerate(d):
    H=p.rect.height; head=[]; items=[]; foot=[]
    for b in p.get_text("dict")["blocks"]:
        for l in b.get("lines",[]):
            y=l["bbox"][1]; spans=l["spans"]
            fonts={s['font'] for s in spans if s['text'].strip()}
            if not fonts: continue
            if y<60 and fonts<= {'WinResearcher','Win---Researcher2'}:
                head.append(''.join(s['text'] for s in spans)); continue
            for s in spans:
                if not s['text']: continue
                kind='z' if s['font']==ZG else ('w' if s['font'] in WIN else 'x:'+s['font'])
                items.append([kind,s['text'],round(l['bbox'][1],1),round(s['size'],1)])
            items.append(['nl','',0,0])
    pages.append({'pdf':pi+1,'head':head,'items':items})
json.dump(pages,open('a081_raw.json','w'),ensure_ascii=False)
import collections
print(collections.Counter(i[0] for p in pages for i in p['items']))
print([p['head'] for p in pages[:3]],[p['head'] for p in pages[400:403]])
