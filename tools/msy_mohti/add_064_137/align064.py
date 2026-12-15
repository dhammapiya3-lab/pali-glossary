# 064: 입력본 쪽 표시 조각(인쇄 쪽 n)마다 4글자 조각 겹침이 가장 큰 PDF 쪽 찾기
import sys,re,glob,collections
sys.path.insert(0,'/home/claude/pali-glossary-work/nsy-msy-pages/도구')
from marktable import marks, plain
MY=re.compile(r'[က-႟]')
def clean(x): return ''.join(MY.findall(re.sub(r'[ဝ၀၁-၉ရ]{1,4}\+','',x)))
def grams(s,k=4): return {s[i:i+k] for i in range(len(s)-k+1)}
book=sys.argv[1]; srcs=sys.argv[2:]
O={int(f[-8:-4]):grams(clean(open(f).read())) for f in glob.glob(f'/home/claude/m/ocr/{book}/*.txt')}
for src in srcs:
    k,f=src.split(':'); path=('/home/claude/src_iapt/raw/'+f+'.html') if k=='pmp' else ('/home/claude/src_iapt/nsy/'+f+'.txt')
    t=plain(open(path).read()); mk=marks(t)
    for i,(v,n,p) in enumerate(mk):
        q=mk[i+1][2] if i+1<len(mk) else min(len(t),p+4000)
        g=grams(clean(t[p:q]))
        if len(g)<80: continue
        sc=sorted(((len(g&s)/len(g),pg) for pg,s in O.items()),reverse=True)[:2]
        print(f'{src}\t{n}\t{p}\t{q}\t{sc[0][1]}\t{sc[0][0]:.2f}\t{sc[1][1]}\t{sc[1][0]:.2f}')
