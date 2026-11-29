#!/usr/bin/env python3
"""DPD CST Bold Definitions MDict(.mdx를 `mdict -x`로 푼 텍스트) → JSON. 실행: python3 -I tools/dpd_bold_parse.py <mdx.txt> <결과 dpd.json>"""
# DPD CST Bold Definitions MDict(텍스트 추출본) → 항목 목록
import re,json,html,unicodedata,sys
def fold(t): return re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c)))
t=open(sys.argv[1],encoding='utf-8').read()
out=[]
for rec in t.split('\n</>\n'):
    rec=rec.strip()
    if not rec: continue
    hw=rec.split('\n',1)[0].strip()
    m=re.search(r'<p>(.*?)</p>',rec,re.S)
    if not m: continue
    body=m.group(1)
    sp=re.findall(r'<span[^>]*>\s*(.*?)\s*</span>',body,re.S)
    ref=sp[0].strip() if sp else ''
    loc=html.unescape(sp[-1].strip()) if len(sp)>1 else ''
    txt=re.sub(r'<span[^>]*>.*?</span>','',body,flags=re.S).replace('<br>','')
    # 표제 굵은 글씨 위치부터의 글
    plain=html.unescape(re.sub(r'<[^>]+>','',txt));plain=re.sub(r'\s+',' ',plain).strip()
    bolds=[html.unescape(re.sub(r'<[^>]+>','',b)).strip() for b in re.findall(r'<b>(.*?)</b>',txt,re.S)]
    # 표제와 같은 굵은 글씨(마지막 . , 뗀) 찾기
    hk=fold(hw);start=-1
    for b in bolds:
        if fold(b)==hk or fold(b).startswith(hk):
            start=plain.find(b.rstrip('.,;: ')) if b.rstrip('.,;: ') else -1
            if start>=0: break
    out.append({'hw':hw,'ref':ref,'loc':loc,'text':plain,'start':start})
json.dump(out,open(sys.argv[2],'w'),ensure_ascii=False)
print(len(out),sum(1 for x in out if x['start']<0))
