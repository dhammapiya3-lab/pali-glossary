import json,re,collections
exec(open('check.py').read().split('random.seed')[0])
# print label per vol/pdf map from tables (pdf -> print)
import csv
PR={}
for vol,f in [(1,'scan-v123/v1_pages.tsv'),(2,'scan-v123/v2_pages.tsv'),(3,'scan-v123/v3_pages.tsv'),(4,'scan-v4/v4_pages.tsv')]:
    for r in csv.DictReader(open(f'{SC}/{f}',encoding='utf-8'),delimiter='\t'): PR[(vol,int(r['PDF쪽']))]=r['인쇄쪽']
st=collections.Counter(); changed=[]
for v in range(5):
    for k,l in enumerate(L[v]):
        if not l or not l[2] or '빠짐' in l[0]: continue
        a,b=spans[v][k]; t=norm(txt[v][a:b])
        if len(t)<60: st['short']+=1; continue
        g=[t[i:i+4] for i in range(0,len(t)-3,2)]
        lab,vol,pdf=l
        m=re.search(r'PDF (\d+)(?:~(\d+))?쪽',lab); p1=int(m.group(1)); p2=int(m.group(2) or p1)
        sc={p:sum(x in O(vol,p) for x in g)/len(g) for p in range(p1-1,p2+2)}
        best=max(sc,key=sc.get); inr=max(sc[p] for p in range(p1,p2+1))
        if p1<=best<=p2 or sc[best]<0.5 or inr>=0.5*sc[best]: st['keep']+=1; continue
        q1=q2=best
        if sc.get(best-1,0)>=0.6*sc[best]: q1=best-1
        if sc.get(best+1,0)>=0.6*sc[best]: q2=best+1
        if q1==best-1 and q2==best+1: st['ambig']+=1; continue
        if not all((vol,p) in PR for p in (q1,q2)): st['noPR']+=1; continue
        a1,a2=PR[(vol,q1)],PR[(vol,q2)]
        if not (a1.isdigit()==a2.isdigit()): st['mix']+=1; continue
        if a1.isdigit():
            new=f'{vol}권 인쇄 {a1}쪽(PDF {q1}쪽)' if q1==q2 else f'{vol}권 인쇄 {a1}~{a2}쪽(PDF {q1}~{q2}쪽)'
        else:
            new=f'{vol}권 앞부분(머리글) PDF {q1}쪽' if q1==q2 else f'{vol}권 앞부분(머리글) PDF {q1}~{q2}쪽'
        changed.append((v,k,lab,new,round(sc[best],2),round(inr,2))); L[v][k]=[new,vol,q1]; st['changed']+=1
print(st); print(*changed[:12],sep='\n')
json.dump(L,open('lab2.json','w'),ensure_ascii=False)
json.dump(changed,open('changed.json','w'),ensure_ascii=False)
