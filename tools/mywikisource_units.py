# ③-사 미얀마어 위키문헌 단행본 닛사야 16쪽 → 곁 사이트 문단
import json,gzip,re,html
d=json.load(gzip.open('wiki_nissaya_16.json.gz'))
U=[];stat={}
for p in d['pages']:
    w=p['wikitext']; w=re.sub(r'\{\{header.*?\n\}\}','',w,flags=re.S)
    w=re.sub(r'<br\s*/?>','\n',w,flags=re.I)
    toks=re.split(r'(<h[1-6][^>]*>.*?</h[1-6]>)',w,flags=re.S|re.I)
    sec=''; buf=[]; n=0
    def flush():
        global n
        t='\n'.join(buf).strip(); buf.clear()
        if t and re.search(r'[က-ဿ]',t):
            n+=1; U.append([p['title'],f"mywikisource {p['pageid']}",str(n),t,'','wiki',sec,0,'',])
    for tk in toks:
        if re.match(r'<h[1-6]',tk,re.I):
            flush(); sec=html.unescape(re.sub(r'<[^>]+>','',tk)).strip(); continue
        for blk in re.split(r'</p>|</div>|\n\s*\n|</poem>',tk):
            t=html.unescape(re.sub(r'<[^>]+>','',blk))
            t='\n'.join(x.strip() for x in t.split('\n') if x.strip() and not re.fullmatch(r'[▬ஜ۩۞\-—]+',x.strip()))
            if not t: continue
            if sum(len(x) for x in buf)+len(t)>900: flush()
            buf.append(t)
    flush(); stat[p['title']]=(p['pageid'],n)
json.dump(U,open('wiki_units.json','w'),ensure_ascii=False)
for k,v in stat.items(): print(v,k)
print(len(U),'문단',sum(len(u[3]) for u in U),'글자')
