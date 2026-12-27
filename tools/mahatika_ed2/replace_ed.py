"""이미 실린 교정판 한 권의 문단을 고친 판으로 바꾼다(문단 수가 같을 때). 실행: python3 replace_ed.py <data 폴더> <u_ed.json>
(2026-12-28: 1권에서 빠져 있던 낱말 사이 빈칸 8곳을 넣을 때 씀) 색인 n-i-69·pmap2도 다시 만듦."""
import json,re,sys,os
src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'add_ed2.py'),encoding='utf-8').read()
exec(src[:src.index('keep=')])   # 읽기·쓰기 함수, 지금 색인을 똑같이 되만들 수 있는지 확인
key=U[0][1]; it=iter(U); n=0
for k in SH:
    ch=False
    for i,u in enumerate(S[k]):
        if u[1]==key:
            v=next(it); assert v[2]==u[2]
            if v!=u: S[k][i]=v; ch=True; n+=1
    if ch: b64w(f'{D}n-s{k}.txt',S[k])
assert next(it,None) is None
ix=index(); b64w(f'{D}n-i-{GI}.txt',ix)
p2={p:[g for g in v if g!=GI] for p,v in meta['pmap2'].items()}
for p in {t[:2] for t in ix}: p2.setdefault(p,[]).append(GI)
meta['pmap2']=dict(sorted((p,v) for p,v in p2.items() if v)); json.dump(meta,open(D+'n-meta.json','w'),ensure_ascii=False)
print(key,'바꾼 문단',n,'낱말',len(was),'→',len(ix))
