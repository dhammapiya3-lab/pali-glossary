import json,re
P=json.load(open('a081_raw.json')); O=json.load(open('a081_lines.json'))
DEP=re.compile(r'^[ါ-ှ]')
TITLE='ဓမ္မပဒအဋ္ဌကထာနိဿယသစ်'
U=[];vag='';story=''
for p,o in zip(P,O):
    # raw line endings (did raw line end with whitespace?)
    raw=[];cur=''
    for k,t,y,sz in p['items']:
        if k=='nl': raw.append(cur);cur=''
        else: cur+=t
    ends=[r.endswith((' ',' ')) for r in raw if r.strip()]
    starts=[r[:1] in (" ","\u00a0") for r in raw if r.strip()]
    lines=o['lines']
    assert len(ends)==len(lines),(p['pdf'],len(ends),len(lines))
    for h in o['head']:
        if re.match(r'^[၀-၉]+-.*ဝဂ်$',h): vag=h
        elif h!=TITLE and re.match(r'^[၀-၉]+-',h): story=h
    out='';prev_end=True
    for l,e,st in zip(lines,ends,starts):
        s=l['t'].strip()
        if not s: continue
        if l['big']:
            if re.match(r'^[၀-၉]+-.*ဝဂ်$',s): vag=s; story=''
            elif re.match(r'^[၀-၉]+-',s): story=s
            out=out.rstrip()+('\n' if out else '')+s+'\n'; prev_end=True; continue
        if not out or out.endswith('\n'): out+=s
        elif (not prev_end and not st) or DEP.match(s): out+=s
        else: out+=' '+s
        prev_end=e
    out=re.sub(r'[ \t]+',' ',out).strip()
    sec=' · '.join(x for x in [vag,story] if x)
    U.append([TITLE,'msy-elibrary 081',str(p['pdf']),out,'','msy',sec,0,''])
json.dump(U,open('u081.json','w'),ensure_ascii=False)
print(len(U),sum(len(u[3]) for u in U))
for i in [0,1,5,392,465]: print(U[i][2],U[i][6],'|',U[i][3][:300].replace('\n','⏎'))
