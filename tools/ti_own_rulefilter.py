# 규칙으로 거르기: 대명사·지시사·의문사·불변사(풀이 표제가 아닌 것)와 뒤에 풀이 글이 없는 것
# 실행: ti_own_extract.py 다음에 같은 작업 폴더에서. 결과 own_keep.json(AI 검토 대상), rule_drop.json
import json,re,unicodedata,collections
def aF(t): return re.sub(r'[^a-z]','',''.join(c for c in unicodedata.normalize('NFD',t.lower()) if not unicodedata.combining(c)))
FUNC=set('''tam evam tesam yam etam ayam kim idam kasma nam yadidam katham aham seyyathidam etesam nesam tasmim pi yesam sudam ja
so sa eso esa tena tassa tasma yasma yatha tatha kho ca va hi nu api ettha tattha idha ime te ye me no ko ka ki imam imesam amhakam
tumhakam tvam mam mayham tuyham asmakam evamevam evameva yo ya yad tad etad kad kacci kena kassa kismim kattha kuto kuhim kada
yena yassa yasmim tato yato ito ato tad atha athava atho iti ce sace yadi yada tada sabbam sesam ubhayam tadubhayam ekam'''.split())
own=json.load(open('own_all.json'))
keep=[];drop=collections.Counter()
for x in own:
    lem=aF(x['lemma'][0])
    after=x['seg'][len(x['tok']):]
    if lem in FUNC: drop['기능어(대명사·지시사·의문사·불변사)']+=1;continue
    if len(lem)<=2: drop['표제가 두 글자 이하']+=1;continue
    if len(re.sub(r'[^\w]','',after))<4: drop['뒤에 풀이 글이 없음']+=1;continue
    keep.append(x)
for i,x in enumerate(keep): x['id']=i
json.dump(keep,open('own_keep.json','w'),ensure_ascii=False)
json.dump(dict(drop),open('rule_drop.json','w'),ensure_ascii=False)
print(len(own),'→',len(keep),dict(drop))
