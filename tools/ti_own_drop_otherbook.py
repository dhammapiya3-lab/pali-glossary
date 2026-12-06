#!/usr/bin/env python3
"""자체 추출 최종 목록(data/ti-own/own-final.json)에서 「DPD가 다른 책(다른 자리)에 같은 구절을 실은 것」을 뺀다.

2026-12-06 사용자 결정(「빼줘」): DPD가 같은 구절을 다른 책에만 굵은 글씨로 실은 경우도 DPD와 겹침으로 보고 자체 추출에서 뺀다.
(tools/ti_own_dedupe_dpd.py는 같은 책 안에서만 겹침을 검사한다 — 그 뒤에 이 도구를 돌린다.)

빼는 기준(둘 중 하나):
 A. 사용자 검토 목록 data/ti-own/review_dpd_overlap_2529.csv 에서 구분이 「다른 책」인 줄
    (표제·풀이 구절 첫 40자·책 이름이 같으면 같은 줄 — 구별부호·대소문자·띄어쓰기 무시)
 C. 위 목록의 「DPD 구절」(DPD 사전에 실린 글) 가운데 하나에 우리 풀이 첫머리 30자가 들어 있고, 그 DPD 항목의 책이 우리 줄의 책과 다름
    (A로 140곳을 빼면 같은 단락·같은 표제로 가려져 있던 줄이 새로 드러나는데, 그 가운데 DPD가 다른 책에 실은 것이 이것으로 걸린다).
    첫머리가 20자보다 짧으면 C는 보지 않는다. 사용자 목록의 「같은 책」 줄은 건드리지 않는다.
뺀 줄은 <출력>.drop 에 이유와 함께 남긴다.

실행: python3 -I tools/ti_own_drop_otherbook.py data data/ti-own/own-final.json data/ti-own/own-final.json
그다음: python3 -I tools/ti_gloss_build.py data glosses
"""
import csv,json,re,sys,collections,unicodedata
D=sys.argv[1].rstrip('/')+'/'
def aF(t): return re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c)))
def tiK(t):
    k=aF(t);k=re.sub(r'(n?ti)$','',k) if len(k)>5 else k
    return re.sub(r'[mn]$','',k)
def st(t):
    k=tiK(t);return k[:-1] if len(k)>3 else k
key=lambda hw,seg,book:(aF(hw),aF(seg)[:40],aF(book))
# A
A={key(x['표제'],x['풀이 구절'],x['책']) for x in csv.DictReader(open(D+'ti-own/review_dpd_overlap_2529.csv',encoding='utf-8-sig')) if x['구분']=='다른 책'}
# C
ROWS=list(csv.DictReader(open(D+'ti-own/review_dpd_overlap_2529.csv',encoding='utf-8-sig')))
SAME={key(x['표제'],x['풀이 구절'],x['책']) for x in ROWS if x['구분']=='같은 책'}
DT=[(aF(x['DPD 구절']),aF(x['DPD 책·자리'].split('·')[0])) for x in ROWS]
O=json.load(open(sys.argv[2]))
keep=[];drop=[];why=collections.Counter()
for r in O:
    w=None
    if key(r[0],r[2],r[4]) in A: w='A 사용자 목록 「다른 책」'
    elif key(r[0],r[2],r[4]) not in SAME:
        s=aF(r[2])[:30];bk=aF(r[4])
        if len(s)>=20 and any(s in t and b!=bk for t,b in DT): w='C DPD 다른 책에 같은 구절'
    if w: why[w]+=1;drop.append(r+[w])
    else: keep.append(r)
print(len(O),'→',len(keep),dict(why))
json.dump(keep,open(sys.argv[3],'w'),ensure_ascii=False)
json.dump(drop,open(sys.argv[3]+'.drop','w'),ensure_ascii=False)
