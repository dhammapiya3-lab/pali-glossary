# ⑥ surya 판독본 가운데 ④·곁 사이트에 없는 쪽(「⑥에만」 341쪽)을 곁 사이트 문단으로
import gzip,json,re,html,sys
SU='/home/claude/pali-glossary-work/nsy-surya/'
pages={}
for l in open(SU+'겹침_쪽별/page.tsv'):
    f=l.rstrip('\n').split('\t')
    if len(f)>2 and f[2]=='⑥에만': pages.setdefault(f[0],set()).add(int(f[1]))
code=lambda b:{'attha':'a','tika':'t','pali':'p','annya':'n'}[b.split('_')[0]]+':'+b.split('_')[1]
NAME={'n:122':'ပြည်ဆရာတော် (ပ)','n:125':'ပြည်ဆရာတော် (စ)','n:126':'ပြည်ဆရာတော် (မ)'}
scan=json.loads(gzip.decompress(__import__('base64').b64decode(open('/home/claude/pali-glossary/nsy-iapt-site/data/n-scan.txt').read())))
U=[]
for b in sorted(pages):
    k=code(b); nm=NAME.get(k) or scan['nsy'][k][2]
    rows={}
    for l in gzip.open(SU+f'data/{b}.jsonl.gz','rt'):
        d=json.loads(l)
        if d['page'] in pages[b]: rows[d['page']]=d
    for p in sorted(rows):
        d=rows[p]
        bl=re.findall(r'<div data-label="(Text|Section-Header)"[^>]*>(.*?)</div>',d['html'],re.S)
        t=' '.join(re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',x))).strip() for _,x in bl)
        t=t.strip()
        if not t: continue
        if d.get('fin')=='length': t+=' …(판독이 쪽 끝까지 가지 못함)'
        U.append([nm,f'surya ⑥ {b}',str(p),t,'','sury','','0',b,[k,p,0,0,'']])
json.dump(U,open('sury.json','w'),ensure_ascii=False)
print(len(U),'쪽', sum(len(u[3]) for u in U),'글자')
