#!/usr/bin/env python3
"""DPD(Digital Pāḷi Dictionary) 표제어의 다른 철자(variant·var_phonetic·var_text 칸) 가운데
겹자음/홑자음(kk/k)·vy/by만 다른 것을 뽑아 data/var/dpd-var.json 으로 만든다.
원문 검색은 입력한 철자 그대로 찾고(2026-12-05 사용자 결정), 이 목록에 같은 낱말로 실린 다른 철자만 따로 모아 보인다.
실행: python3 -I tools/dpd_var_build.py <dpd-db 저장소의 db/backup_tsv 폴더> data/var/dpd-var.json
자료: github.com/digitalpalidictionary/dpd-db (CC BY-NC-SA 4.0, Bodhirasa Bhikkhu)
"""
import csv,sys,re,json,unicodedata,glob,os
csv.field_size_limit(10**9)
def fold(s): return unicodedata.normalize('NFC',''.join(c for c in unicodedata.normalize('NFD',s) if not unicodedata.combining(c))).lower()
def deg(s): return re.sub(r'([bcdgjklmnprstvy])\1',r'\1',s.replace('by','vy'))
pairs={}
for f in sorted(glob.glob(os.path.join(sys.argv[1],'dpd_headwords_part_*.tsv'))):
    for r in csv.DictReader(open(f,encoding='utf-8'),delimiter='\t'):
        lem=fold(re.sub(r'\s+\d.*$','',r['lemma_1']).strip())
        if not re.fullmatch(r'[a-zṃṅñṭḍṇḷ]+',lem): continue
        for col in ('variant','var_phonetic','var_text'):
            for v in re.split(r'[,;]\s*',r[col] or ''):
                v=fold(v.strip())
                if v and v!=lem and re.fullmatch(r'[a-zṃṅñṭḍṇḷ]+',v) and deg(v)==deg(lem):
                    pairs[tuple(sorted((lem,v)))]=1
out=sorted(pairs)
os.makedirs(os.path.dirname(sys.argv[2]),exist_ok=True)
json.dump({'src':'DPD (Digital Pāḷi Dictionary, github.com/digitalpalidictionary/dpd-db, CC BY-NC-SA 4.0) — 표제어의 variant·var_phonetic·var_text 가운데 겹자음/홑자음·vy/by만 다른 것','pairs':out},open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
print(len(out))
