import json,re
U=json.load(open('u081.json'))
def fx(t):
    t=re.sub(r'([ိီုူံ])ေ([က-အဿ](?:္[က-အ])?)',r'\1\2ေ',t)
    t=t.replace('ေဩာ်','ဪ')
    t=re.sub(r'([က-အ][ျြ]?)ႋ',r'င်္\1ိ',t)
    t=re.sub(r'([က-အ][ျြ]?[ါာိီုူံ]*)ၤ',r'င်္\1',t)
    t=re.sub(r'([ံိီုူ])\1+',r'\1',t)
    return t
n=0
for u in U:
    a=u[3]; u[3]=fx(a); u[6]=fx(u[6]); n+=a!=u[3]
json.dump(U,open('u081f.json','w'),ensure_ascii=False)
t='\n'.join(u[3] for u in U)
print(n, len(re.findall(r'[ၠ-႟]',t)), len(re.findall(r'[ိီုူံ]ေ',t)))
print(re.findall('.{0,8}င်္ချို.{0,4}',t)[:3], re.findall('.{0,5}ပဒုဋ္ဌေန.{0,3}',t)[:2])
