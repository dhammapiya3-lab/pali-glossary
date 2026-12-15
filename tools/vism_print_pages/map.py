import re,json,html,unicodedata,base64,gzip,csv,sys,collections
IN='/home/claude/vm/in'; SITE='/home/claude/pali-glossary/nsy-iapt-site/data'
SC='/home/claude/pali-glossary-work/vism-mahasi'
def strip(s): return html.unescape(re.sub(r'<[^>]+>','',s))
# 1) units with line offsets (same filter as tools/vism_mahasi_units.py)
U={}
for v in range(5):
    raw=open(f'{IN}/08_visuddhimagga_0{v}.html',encoding='utf-8').read()
    full=strip(raw)
    off=0; n=0; lines=raw.split('\n'); res=[]
    note=False
    for line in lines:
        sl=strip(line); lpos=off; off+=len(sl)+1
        L=line.strip()
        if not L: continue
        if L=='---' or L.startswith('<hr'): note=True; continue
        m=re.match(r'<h([234])>(.*?)</h\1>',L)
        t=re.sub(r'\s+',' ',strip(L)).strip()
        if m: note=False; continue
        if 'page_number' in L: note=False; continue
        if not t: continue
        if t=='မှတ်ချက်': note=True; continue
        n+=1
        lead=len(sl)-len(sl.lstrip())
        res.append((lpos+lead,lpos+len(sl.rstrip()),t))
    assert off-1==len(full),(v,off,len(full))
    U[v]=res
    print(v,len(res))
json.dump({v:[[a,b] for a,b,t in U[v]] for v in U},open('/home/claude/vm/w/spans.json','w'))
# compare with site units
def load(i):
    return json.loads(gzip.decompress(base64.b64decode(open(f'{SITE}/n-s{i}.txt').read().strip())))
site=[]
for i in range(114,118): site+=load(i)
print(len(site), site[0][:3], len(site[0]))
cnt=collections.Counter(); bad=0
for u in site:
    v=int(u[1][-1]); k=int(u[2])-1
    t=unicodedata.normalize('NFC',U[v][k][2].replace('\xa0',' '))
    t=re.sub(r'\s+',' ',t).strip()
    if t!=u[3]: bad+=1
    cnt[v]+=1
print(cnt,'mismatch',bad)
