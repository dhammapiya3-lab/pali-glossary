# 위방가(07_abhidhamma_02) 10~12장 제목 줄 고침 (2026-12-15) — pndaza 판은 장 이름(h1) 바로 뒤에 괄호 풀이를 같은 h1(class not_toc)로 적어,
# 문단 만들 때 괄호 풀이가 장 이름 자리를 덮어썼다. 괄호 풀이로 시작하는 제목 줄 앞에 장 이름을 되살리고, 그 장 이름 낱말을 색인에도 더한다.
# 실행: python3 -I fix_vibhanga_titles.py <곁 사이트 data 폴더>
import json,gzip,base64,re,sys,unicodedata
D=sys.argv[1].rstrip('/')+'/'
r=lambda p:json.loads(gzip.decompress(base64.b64decode(open(p).read())))
wr=lambda p,o: open(p,'w').write(base64.b64encode(gzip.compress(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode(),9,mtime=0)).decode())
FIX={'(ဗောဇ္ဈင်ခုနစ်ပါးတို့ကို ဝေဖန်၍ပြသော ဝိဘင်း)':'၁၀-ဗောဇ္ဈင်္ဂဝိဘင်္ဂ','(မဂ္ဂင်ရှစ်ပါးတို့ကို ဝေဖန်၍ပြသောဝိဘင်း)':'၁၁-မဂ္ဂင်္ဂဝိဘင်္ဂ','(ဈာန်တရားတို့ကို ဝေဖန်၍ ပြသော ဈာနဝိဘင်း)':'၁၂-ဈာနဝိဘင်္ဂ'}
def fold(s):
    s=unicodedata.normalize('NFD',s); s=re.sub(r'[̀-ͯ​-‍]','',s); return unicodedata.normalize('NFC',s).lower()
TOK=re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+',re.U)
m=json.load(open(D+'n-meta.json')); touched=set()
for k in m['trShards']:
    S=r(f'{D}n-s{k}.txt'); n=0
    for u in S:
        if str(u[1]).endswith('07_abhidhamma_02') and str(u[6]).split(' · ')[0] in FIX:
            u[6]=FIX[str(u[6]).split(' · ')[0]]+' · '+u[6]; n+=1
    if n: wr(f'{D}n-s{k}.txt',S); touched.add(k); print('조각',k,'문단',n)
for name in FIX.values():
    for t in {t for t in TOK.findall(fold(name)) if len(t)>=2}:
        ids=[i for i in m['pmap2'].get(t[:2],[]) if 51<=i<=66]  # 성전 번역(mm_tr46) 색인
        ix=r(f'{D}n-i-{ids[-1]}.txt'); ix[t]=sorted(set(ix.get(t,[]))|touched); wr(f'{D}n-i-{ids[-1]}.txt',ix); print('색인',ids[-1],t)
