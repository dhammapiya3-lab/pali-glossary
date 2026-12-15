import json,re,subprocess
from wininnwa import conv
P=json.load(open('a081_raw.json'))
DEP=re.compile(r'^[ါ-ှၚ-႟]')
# 1) per page token list: lines of segments
pages=[]
zs=[]
for p in P:
    lines=[];cur=[]
    for k,t,y,sz in p['items']:
        if k=='nl':
            if cur: lines.append(cur)
            cur=[];continue
        kk='z' if k=='z' else 'w'
        if cur and cur[-1][0]==kk and cur[-1][2]==sz: cur[-1][1]+=t
        else: cur.append([kk,t,sz])
    if cur: lines.append(cur)
    pages.append(lines)
# 2) merge z across line breaks into page-level stream with markers
for lines in pages:
    for ln in lines:
        for seg in ln:
            if seg[0]=='z':
                seg.append(len(zs)); zs.append(seg[1])
json.dump(zs,open('/tmp/zs.json','w'),ensure_ascii=False)
open('/tmp/zc.js','w').write("const R=require('/home/claude/nodejs/node_modules/rabbit-node');const fs=require('fs');const a=JSON.parse(fs.readFileSync('/tmp/zs.json'));fs.writeFileSync('/tmp/zu.json',JSON.stringify(a.map(s=>R.zg2uni(s))));")
subprocess.run(['node','/tmp/zc.js'],check=True)
zu=json.load(open('/tmp/zu.json'))
out=[]
for p,lines in zip(P,pages):
    L=[]
    for ln in lines:
        parts=[];kinds=set()
        for seg in ln:
            if seg[0]=='z': parts.append(zu[seg[3]]); kinds.add('z')
            else:
                t=seg[1]
                if seg[2]>=18: t=t.replace(' ','')
                parts.append(conv(t)); kinds.add('W%d'%seg[2])
        s=''.join(parts)
        big=all(seg[0]=='w' and seg[2]>=18 for seg in ln)
        L.append({'t':s,'big':big})
    out.append({'pdf':p['pdf'],'head':[conv(h) for h in p['head'][1:]],'lines':L})
json.dump(out,open('a081_lines.json','w'),ensure_ascii=False,indent=0)
