"""대복주 닛사야 문단 → 로마자 빠알리 낱말(찾기용). 닛사야 짝 「빠알리၊ 풀이။」의 빠알리 쪽 낱말은 모두,
풀이·괄호 속에서는 6차 결집본에 그대로 있는 낱말(5글자 이상)만 뽑는다. 낱말 안에 빈칸이 낀 곳은 붙인 꼴이 6차 결집본에 있으면 붙인 꼴도 넣는다."""
import re,os,sys,json,gzip,base64,glob,unicodedata
HERE=os.path.dirname(os.path.abspath(__file__)); REPO=os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0,os.path.join(REPO,'tools')); from my2roman import conv
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def norm(w): return unicodedata.normalize('NFC',w).lower().replace('ṁ','ṃ')
def vri_words():
    W=set()
    def walk(o):
        if isinstance(o,str): W.update(norm(x) for x in re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',o)))
        elif isinstance(o,list):
            for x in o: walk(x)
        elif isinstance(o,dict):
            for x in o.values(): walk(x)
    for p in glob.glob(REPO+'/data/vri/vri-*.txt'):
        if '-i-' not in p: walk(b64r(p))
    return W
def fix(s):   # 이 책 글자 관례: ဥ+받침/겹침 = ဉ, သြ = ဩ
    return re.sub('သြ(?![ါ-ဲ])','ဩ',re.sub('သြော','ဩ',re.sub('ဥ(?=[္်ှ])','ဉ',s)))
RUN=re.compile('[က-ဿၐ-႟]+')
SYL="(?:(?:ဉ်(?=[က-ဠ])|င်္|(?![ရဟ]ှ)[က-ဠဿ][ျြွှ]*(?:္|(?:ေ[ါာ]်?|ေ|[ါာိီုူ])?ံ?))|အ(?:ေ[ါာ]|[ါာိီုူေ])?ံ?|[ဣဤဥဦဧဩဪ]ံ?)"
PALI=re.compile(f'(?:{SYL})+$')
def rom(t): return norm(conv(fix(t)))
def ok(t): return bool(PALI.match(fix(t)))
def clean(s): return re.sub(r'‹[^›]*›|⁽[^⁾]*⁾|\*[¹²³⁰-⁹]+|\[[^\]]*\]|\(앞 쪽에서 이어짐\)','',s)
def words(u,W):
    out={}   # 순서 지키는 집합
    st=dict(pair=0,pair_vri=0,joined=0,gloss=0)
    for f in (3,4):
        for ch in re.split('[။()\n“”]|→',clean(u[f])):
            left,sep,right=ch.partition('၊')
            L=RUN.findall(left); paired=bool(sep) and f==3
            for i,t in enumerate(L):
                if ok(t):
                    r=rom(t)
                    if paired:
                        st['pair']+=1; st['pair_vri']+=r in W; out[r]=1
                    elif len(r)>=5 and r in W: out[r]=1; st['gloss']+=1
                for n in (2,3):     # 빈칸이 낀 낱말
                    j=''.join(L[i:i+n])
                    if paired and len(L)>=i+n and ok(j):
                        r=rom(j)
                        if len(r)>=6 and r in W and not all(ok(x) and rom(x) in W for x in L[i:i+n]): out[r]=1; st['joined']+=1
            for t in RUN.findall(right):
                if ok(t) and len(rom(t))>=5 and rom(t) in W: out[rom(t)]=1; st['gloss']+=1
    return [w for w in out if len(w)>=2 and w not in ('sabho','nacce')],st   # သဘော·နစ်စေ 토막은 미얀마어
