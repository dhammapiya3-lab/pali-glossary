#!/usr/bin/env python3
"""개념정의 문서(docx·txt)에 적힌 닛사야 쪽수를 기계로 검사한다 — 「내보내기 전 마지막 검사」(claude/닛사야_쪽수_지침.md, 2026-12-12).

실행: python3 -I tools/nsy_page_check.py <문서.docx|.txt> <OCR 폴더(ocr)> data > 검사결과.tsv
  OCR 폴더 = 저장소 갈래 nsy-ocr-s01~s10 의 ocr/ 를 한 곳에 모은 것(ocr/<저장소>/<파일>.jsonl)
찾는 것: 한 문단 안의 「책 131 … 인쇄 315쪽」·「인쇄 76~77쪽(PDF 87~88쪽)」 꼴. 책 번호는 그 문단에서 쪽수 바로 앞에 나온 「책 N」
  (5자리 = 빠알리 닛사야 p:N, 3자리 = 주석서 a:N 또는 복주석서 t:N — 인용 글이 더 잘 맞는 쪽).
  인용 글 = 그 문단에서 쪽수 앞에 있는 미얀마 글자 덩어리(가장 가까운 것).
검사: ① PDF 쪽이 적혀 있으면 「PDF − 인쇄」가 data/nsy/nsy-print.json 의 차이와 같은지
      ② 인용 글(4글자 조각)이 그 PDF 쪽(차이표로 셈)과 다음 쪽 OCR 글에 얼마나 있는지(0~1), 책 전체에서 가장 잘 맞는 PDF 쪽
판정: 맞음 / 쪽 의심(다른 쪽이 훨씬 잘 맞음) / 차이표 다름 / 차이표 없음(PDF 쪽을 셀 수 없어 책 전체에서 찾은 쪽만 보임) / 책 미확인 / 인용 없음 / OCR 없음(그 쪽을 읽지 않음)
걸린 곳은 반드시 스캔 그림으로 다시 확인한다(OCR은 틀릴 수 있다). 이 도구는 쪽수를 고치지 않는다.
"""
import json,re,sys,os,glob,zlib,unicodedata,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from my2roman import conv
DOC,O,D=sys.argv[1],sys.argv[2].rstrip('/')+'/',sys.argv[3].rstrip('/')+'/'
REP={'pali_nissaya_new':'p','attha_nissaya_new':'a','tika_nissaya_new':'t'}
def fold(t):
    t=unicodedata.normalize('NFD',t); return ''.join(c for c in t if not unicodedata.combining(c)).lower()
MYW=re.compile(r'[က-႟]+')
def grams(t):
    s=set()
    for x in MYW.findall(t):
        w=re.sub('[^a-z]','',fold(conv(x)))
        if len(w)<3: continue
        w='_'+w+'_'
        for i in range(len(w)-3): s.add(zlib.crc32(w[i:i+4].encode()))
    return s
if DOC.endswith('.docx'):
    import docx; PARAS=[p.text for p in docx.Document(DOC).paragraphs]
else: PARAS=open(DOC,encoding='utf-8').read().split('\n')
PR=json.load(open(D+'nsy/nsy-print.json'))
OCR={}
def book(k):
    if k in OCR: return OCR[k]
    r={'p':'pali_nissaya_new','a':'attha_nissaya_new','t':'tika_nissaya_new'}[k[0]]
    f=f'{O}{r}/{k[2:]}.jsonl'; d=None
    if os.path.exists(f):
        d={}
        for l in open(f):
            j=json.loads(l); d[j['p']]=grams(j['t'])
    OCR[k]=d; return d
def off(k,pdf=None,prn=None):
    for a,b,o in PR.get(k,[]):
        if pdf is not None and a<=pdf<=b: return o
        if prn is not None and a<=prn+o<=b: return o
    return None
CIT=re.compile(r'인쇄\s*(\d+)(?:\s*[~–-]\s*(\d+))?\s*쪽(?:\s*\(\s*PDF\s*(\d+)(?:\s*[~–-]\s*(\d+))?\s*쪽\s*\))?')
BK=re.compile(r'(책|attha|tika|pali)[\s_-]*(\d{3,5})')
QT=re.compile(r'[က-႟][က-႟\s…\.,;:\-–—၊။()\[\]⟨⟩?+\'"“”‘’…]*[က-႟]')
print('\t'.join(['문단','책','인쇄','적힌 PDF','차이표 PDF','판정','적힌 쪽 일치(0~1)','책 전체 최고 PDF 쪽','최고 일치','인용 앞부분','문맥']))
cnt=collections.Counter(); LAST=None
for pi,t in enumerate(PARAS,1):
    for m in CIT.finditer(t):
        pre=t[:m.start()]; bks=BK.findall(pre)
        post=t[m.end():]; nx=CIT.search(post); post=post[:nx.start()] if nx else post
        qa=[q for q in QT.findall(post) if len(MYW.findall(q))>=3] if re.match(r'\s*[^\s\w]{0,4}\s*:?\s*["“「]',post) else []
        qs=[q for q in QT.findall(pre) if len(MYW.findall(q))>=3]
        quote=qa[0] if qa else (qs[-1] if qs else '')
        if not bks and '같은 책' in pre[-30:] and LAST: bks=[LAST]
        prn,prn2,pdf,pdf2=[int(x) if x else None for x in m.groups()]
        ctx=t[max(0,m.start()-40):m.end()+5].replace('\t',' ').replace('\n',' ')
        row=[str(pi),'',m.group(0).split('(')[0].strip(),f'{pdf}'+(f'~{pdf2}' if pdf2 else '') if pdf else '','','','','','',quote[:40],ctx]
        if not bks: row[5]='책 미확인'; cnt[row[5]]+=1; print('\t'.join(row)); continue
        LAST=bks[-1]; w,n=bks[-1]; cands=[f'p:{n}'] if len(n)==5 else ([f'a:{n}'] if w=='attha' else [f't:{n}'] if w=='tika' else [f'a:{n}',f't:{n}'])
        cands=[k for k in cands if book(k)]
        if not cands: row[1]=n; row[5]='OCR 없음'; cnt[row[5]]+=1; print('\t'.join(row)); continue
        g=grams(quote)
        def frac(k,q): 
            pg=book(k).get(q); return len(g&pg)/len(g) if pg is not None and g else None
        best=[]
        for k in cands:
            for q in book(k): f=frac(k,q); best.append((f or 0,k,q))
        best.sort(reverse=True)
        k=best[0][1] if g else cands[0]
        row[1]=k
        o=off(k,pdf=pdf) if pdf else off(k,prn=prn)
        exp=prn+o if o is not None else None
        row[4]=str(exp) if exp is not None else ''
        if not g: v='인용 없음'
        else:
            bk=[b for b in best if b[1]==k][0]; row[7]=str(bk[2]); row[8]=f'{bk[0]:.2f}'
            page=pdf or exp
            if page is None: v='차이표 없음'
            else:
                last=(pdf2 or (exp+(prn2-prn) if prn2 and exp is not None else None) or page)+1
                fs=[frac(k,q) for q in range(page,last+1)]; fs=[x for x in fs if x is not None]
                if not fs: v='OCR 없음'
                else:
                    f=max(fs); row[6]=f'{f:.2f}'
                    v='맞음' if f>=0.5 or f>=bk[0]-0.1 else '쪽 의심'
                if pdf and exp is not None and pdf!=exp and v=='맞음': v='차이표 다름'
                if pdf and o is None and v=='맞음': v='맞음(차이표 없음)'
        row[5]=v; cnt[v]+=1; print('\t'.join(row))
print('검사한 쪽수',sum(cnt.values()),dict(cnt),file=sys.stderr)
