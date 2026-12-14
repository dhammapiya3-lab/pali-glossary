"""실행: python3 -I tools/vism_mahasi_units.py <08_visuddhimagga_00~04.html 폴더(sayadawtejinda/tipitaka 022dede data/)> <출력.jsonl>
곁 사이트에 붙이는 방법(2026-12-15): 새 조각 n-s114~117, 따로 색인 n-i-47(n-meta.json의 pmap2) — 기존 조각·색인은 그대로. 작업 저장소 vism-mahasi/add_tr.py.
마하시 사야도 『청정도론 미얀마어 번역』(sayadawtejinda/tipitaka data/08_visuddhimagga_0*.html) → 곁 사이트 문단.
한 줄 = [책 제목(미얀마어), 출처 키, 문단 순번, 본문, '', 'mmtr', 제목(§단락·장 제목), 빠알리 미얀마판 쪽(0=모름), '']
빠알리 쪽: 글 속 [N] = 6차 결집본 『Visuddhimagga』 미얀마판 N쪽이 시작되는 자리(1·2권 → 빠알리 1권, 3·4권 → 2권).
§단락: 「N။」으로 시작하는 줄의 N(6차 결집본 단락 번호). 각주 블록(--- 뒤, 「မှတ်ချက်」 뒤)은 제목에 (각주)."""
import re,json,sys,html,unicodedata
D='၀၁၂၃၄၅၆၇၈၉'
def num(s):
    s=s.replace('ဝ','၀')
    return int(''.join(str(D.index(c)) for c in s))
SRC=sys.argv[1]; OUT=sys.argv[2]
TITLE={0:'ဝိသုဒ္ဓိမဂ်-မြန်မာပြန် (နိဒါန်း)',1:'ဝိသုဒ္ဓိမဂ်-မြန်မာပြန် ပဌမတွဲ',2:'ဝိသုဒ္ဓိမဂ်-မြန်မာပြန် ဒုတိယတွဲ',3:'ဝိသုဒ္ဓိမဂ်-မြန်မာပြန် တတိယတွဲ',4:'ဝိသုဒ္ဓိမဂ်-မြန်မာပြန် စတုတ္ထတွဲ'}
out=[]
for v in range(5):
    key=f'sayadawtejinda/tipitaka 08_visuddhimagga_0{v}'
    s=open(f'{SRC}/08_visuddhimagga_0{v}.html',encoding='utf-8').read()
    s=unicodedata.normalize('NFC',s).replace('\xa0',' ')
    h3=h4='';para='';page=0;fpage='';note=False;n=0
    for line in s.split('\n'):
        line=line.strip()
        if not line: continue
        if line=='---' or line.startswith('<hr'): note=True; continue
        m=re.match(r'<h([234])>(.*?)</h\1>',line)
        t=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','',line))).strip()
        if m:
            if m.group(1) in '23': h3=t;h4=''
            else: h4=t
            note=False; continue
        if 'page_number' in line: fpage=t.strip('[]'); note=False; continue
        if not t: continue
        if t=='မှတ်ချက်': note=True; continue
        if note and not re.match(r'^[၀-၉]+\s*[-‐–]',t): note=False
        pm=re.match(r'^(?:\[([၀-၉ဝ]+)[\]\)]†?\s*)?([၀-၉][၀-၉ဝ]*)\s*†?\s*[။၊]',t)
        if pm and not note and v>0:
            try: para=str(num(pm.group(2)))
            except: pass
        pre=page
        for b in re.findall(r'\[([၀-၉][၀-၉ဝ]*)[\]\)]',t):
            try: page=num(b)
            except: pass
        if re.match(r'^\[([၀-၉][၀-၉ဝ]*)[\]\)]',t): pre=page
        n+=1
        head=' · '.join(x for x in [('§'+para) if para and v>0 else '', h3, h4, ('책 '+fpage+'쪽') if v==0 and fpage else '', '(각주)' if note else ''] if x)
        out.append([TITLE[v],key,str(n),t,'','mmtr',head,pre if v>0 else 0,''])
with open(OUT,'w') as f:
    for u in out: f.write(json.dumps(u,ensure_ascii=False)+'\n')
import collections
print(len(out),collections.Counter(u[1] for u in out),sum(len(u[3]) for u in out))
