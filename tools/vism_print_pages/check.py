import json,random,re,collections
SC='/home/claude/pali-glossary-work/vism-mahasi'
L={int(k):v for k,v in json.load(open('lab.json')).items()}
spans={int(k):v for k,v in json.load(open('spans.json')).items()}
import html
def strip(s): return html.unescape(re.sub(r'<[^>]+>','',s))
txt={v:strip(open(f'/home/claude/vm/in/08_visuddhimagga_0{v}.html',encoding='utf-8').read()) for v in range(5)}
def norm(s): return ''.join({'၀':'ဝ','ါ':'ာ'}.get(c,c) for c in s if 'က'<=c<='႟' and not '၁'<=c<='၉')
ocr={}
def O(vol,p):
    k=(vol,p)
    if k not in ocr:
        f=f'{SC}/scan-v4/ocr/{p:03d}.txt' if vol==4 else f'{SC}/scan-v123/ocr/v{vol}/{p:03d}.txt'
        try: s=norm(open(f,encoding='utf-8').read())
        except: s=''
        ocr[k]=set(s[i:i+4] for i in range(len(s)-3))
    return ocr[k]
random.seed(7); res=collections.Counter(); bad=[]
cands=[(v,k) for v in range(5) for k,l in enumerate(L[v]) if l and l[2]]
for v,k in random.sample(cands,600):
    a,b=spans[v][k]; t=norm(txt[v][a:b])
    if len(t)<80: res['short']+=1; continue
    g=[t[i:i+4] for i in range(0,len(t)-3,2)]
    lab,vol,pdf=L[v][k]
    m=re.search(r'PDF (\d+)(?:~(\d+))?쪽',lab); p1=int(m.group(1)); p2=int(m.group(2) or p1)
    sc={p:sum(x in O(vol,p) for x in g)/len(g) for p in range(p1-3,p2+4)}
    best=max(sc,key=sc.get)
    if p1<=best<=p2: res['ok']+=1
    elif abs(best-p1)<=1 or abs(best-p2)<=1: res['near1']+=1; bad.append((v,k,lab,best,round(sc[best],2),round(max(sc[p] for p in range(p1,p2+1)),2)))
    else: res['off']+=1; bad.append((v,k,lab,best,round(sc[best],2),round(max(sc[p] for p in range(p1,p2+1)),2)))
print(res); print(*bad[:25],sep='\n')
