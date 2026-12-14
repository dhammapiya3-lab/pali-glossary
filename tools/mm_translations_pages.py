# 번역본 문단 → 6차 결집본 빠알리 쪽(sayadawtejinda/tipitaka data/mm_split 글 대조). 다음 단계 tools/mm_translations_link.py (u[7]=쪽, u[8]=빠알리 책, u[10]=같은 쪽 닛사야 [조각,번호], n-scan.txt nsyu). 2026-12-15
import json,re,bisect,pickle,collections
MAP={'08_visuddhimagga_01':'annya_bi_01','08_visuddhimagga_02':'annya_bi_01','08_visuddhimagga_03':'annya_bi_02','08_visuddhimagga_04':'annya_bi_02',
     '08_dhammapada_01':'attha_ku_02_01','08_dhammapada_02':'attha_ku_02_02'}
for i in range(1,8): MAP[f'08_jataka_0{i}']=f'attha_ku_zat_0{i}'
def norm(s): return re.sub(r'[^က-၉]','',re.sub(r'<[^>]+>','',s)).replace('ါ','ာ').replace('်','').replace('့','')
BOOK={}
for pb in set(MAP.values()):
    d=json.load(open(f'/tmp/stt/data/mm_split/{pb}.json',encoding='utf-8'))
    # only portions belonging to translation files? mm_split html per page; may contain multiple mm files
    txt='';starts=[];pages=[]
    for p in sorted(d,key=lambda x:int(x)):
        starts.append(len(txt)); pages.append(int(p)); txt+=norm(d[p])
    BOOK[pb]=(txt,starts,pages)
S=pickle.load(open('/tmp/S.pkl','rb'))
res={};stat=collections.Counter()
for k in range(114,len(S)):
    for i,u in enumerate(S[k]):
        fid=u[1].split()[-1]; pb=MAP.get(fid)
        if not pb: stat['00 서문']+=1; continue
        txt,starts,pages=BOOK[pb]; n=norm(u[3])
        pos=-1
        for L in (40,24,14):
            if len(n)>=L:
                key=n[:L]; pos=txt.find(key)
                if pos>=0 and txt.find(key,pos+1)<0: break
                if pos>=0: # ambiguous: try a middle chunk
                    mid=n[len(n)//2:len(n)//2+L]
                    if len(mid)==L and txt.count(mid)==1: pos=txt.find(mid); break
        if pos<0: stat['못 찾음']+=1; continue
        pg=pages[bisect.bisect_right(starts,pos)-1]
        res[(k,i)]=(pb,pg); stat['찾음']+=1
print(stat)
pickle.dump(res,open('pages.pkl','wb'))
# compare with vism bracket pages
c=collections.Counter()
for (k,i),(pb,pg) in res.items():
    u=S[k][i]
    if pb.startswith('annya') and u[7]: c[pg-u[7]]+=1
print('청정도론 (mm_split 쪽 − 괄호 쪽)',c.most_common(6))
