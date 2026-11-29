#!/usr/bin/env python3
"""닛사야 스캔 PDF마다 「책에 인쇄된 쪽수 = PDF 쪽 − 차이」 표를 만든다 → data/nsy/nsy-print.json

근거: 각 PDF의 여러 쪽 위쪽 띠(약 1.7인치)를 250dpi로 그려 Tesseract(미얀마어 tessdata_fast mya)로 읽고,
      양쪽 모서리(가로 30% 안쪽 제외)에 있는 미얀마 숫자를 인쇄 쪽수 후보로 삼는다.
      (가운데의 파란 상자는 닛사야 앱이 붙인 원문 쪽 표시라 뺀다.)
판정: 쪽마다 「PDF 쪽 − 후보」 차이를 모아,
      - 가장 많은 차이가 3쪽 이상에서 나오고, 둘째 차이의 두 배 이상이며, 읽힌 쪽의 40% 이상이면 → 그 책 전체에 그 차이
      - 차이가 책 중간에 바뀌면(두 덩어리가 각각 3쪽 이상 이어지고 읽힌 쪽의 70% 이상) → 덩어리마다
      - 그 밖에는 싣지 않는다(화면은 PDF 쪽만 보임).
      1차 14쪽, 판정이 안 된 책은 2차로 24쪽을 더 읽어 합친다.
실행: python3 -I tools/nsy_print_pages.py <pndaza 세 저장소를 받은 폴더> <sizes.txt> data
      (TESSDATA_PREFIX 폴더에 mya.traineddata 필요. 세 저장소의 assets/books/pdf 가 모두 받아져 있어야 함)
결과: {"p:10101": [[첫 PDF 쪽, 끝 PDF 쪽, 차이], …], …}
"""
import subprocess,sys,os,re,io,csv,json,collections,tempfile
DIG='၀၁၂၃၄၅၆၇၈၉'
REPO={'p':'pali_nissaya_new','a':'attha_nissaya_new','t':'tika_nissaya_new'}

def header_numbers(pdf,page,tmpdir):
    base=os.path.join(tmpdir,'h')
    subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-r','250','-gray','-png','-x','0','-y','0','-W','100000','-H','420',pdf,base],check=True,capture_output=True)
    f=[x for x in os.listdir(tmpdir) if x.startswith('h-') and x.endswith('.png')]
    if not f: return []
    fp=os.path.join(tmpdir,f[0])
    out=subprocess.run(['tesseract',fp,'-','-l','mya','--psm','11','-c','tessedit_create_tsv=1'],capture_output=True,text=True).stdout
    os.remove(fp)
    W=None;res=[]
    for row in csv.DictReader(io.StringIO(out),delimiter='\t',quoting=csv.QUOTE_NONE):
        if row['level']=='1': W=int(row['width'])
        t=row.get('text') or ''
        if row['level']=='5' and W and re.search('[၀-၉]',t) and not re.search('[က-အ]',t):
            cx=(int(row['left'])+int(row['width'])/2)/W
            if cx<0.3 or cx>0.7:
                m=re.search(r'\d{1,4}',''.join(str(DIG.index(c)) if c in DIG else c for c in t))
                if m: res.append(int(m.group()))
    return res

def pages(n,k,shift):
    # 1차: 0.04~0.96 사이 14쪽(양끝 포함), 2차: 0.06~0.96 사이 24쪽(칸 가운데)
    if shift==0: return sorted(set(max(1,min(n,round(n*(0.04+0.92*j/(k-1))))) for j in range(k)))
    return sorted(set(max(1,min(n,round(n*(0.06+0.9*(j+shift)/k)))) for j in range(k)))

def judge(n,samples):
    read=[(pg,{pg-v for v in vals if 0<=pg-v<pg}) for pg,vals in samples]
    read=[(pg,os_) for pg,os_ in read if os_]
    c=collections.Counter(o for _,os_ in read for o in os_)
    if not c: return None
    top=c.most_common(2);n1=top[0][1];n2=top[1][1] if len(top)>1 else 0
    if n1>=3 and n1>=2*n2 and n1>=0.4*len(read): return [[1,n,top[0][0]]]
    segs=[]
    for pg,os_ in sorted(read):
        o=max(os_,key=lambda x:c[x])
        if segs and segs[-1][2]==o: segs[-1][1]=pg;segs[-1][3]+=1
        else: segs.append([pg,pg,o,1])
    good=[s for s in segs if s[3]>=3]
    if len(good)>=2 and sum(s[3] for s in good)>=0.7*len(read):
        return [[1 if i==0 else s[0], n if i==len(good)-1 else s[1], s[2]] for i,s in enumerate(good)]
    return None

def main():
    root,sizes,data=sys.argv[1],sys.argv[2],sys.argv[3]
    out={}
    with tempfile.TemporaryDirectory() as tmp:
        for line in open(sizes):
            r,fn,_=line.split();k=r[0]+':'+fn[:-4]
            pdf=os.path.join(root,REPO[r[0]],'assets/books/pdf',fn)
            try: n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
            except Exception: continue
            samp=[[pg,header_numbers(pdf,pg,tmp)] for pg in pages(n,14,0)]
            res=judge(n,samp)
            if res is None:
                samp+=[[pg,header_numbers(pdf,pg,tmp)] for pg in pages(n,24,0.5)]
                res=judge(n,samp)
            if res: out[k]=res
            print(k,res,flush=True)
    json.dump(out,open(os.path.join(data,'nsy','nsy-print.json'),'w'),separators=(',',':'),sort_keys=True)
    print('books with printed pages:',len(out))

if __name__=='__main__': main()
