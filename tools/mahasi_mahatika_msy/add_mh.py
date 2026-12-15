"""곁 사이트에 마하시 대복주 닛사야 msy 014~017 문단(u_mh.json)을 더하고, 같은 글인 NsyUni 158·159 문단을 뺀다 (2026-12-15).
「같은 글은 한 곳에만」: NsyUni 158·159(본 사이트 DB에 없던 145문단)는 msy 글에 모두 들어 있으므로 곁 사이트에서는 msy만 둔다.
실행: python3 add_mh.py <곁 사이트 data 폴더> <u_mh.json>"""
import json, gzip, base64, re, unicodedata, collections, sys
D = sys.argv[1].rstrip('/') + '/'
def b64w(p, o): open(p, 'w').write(base64.b64encode(gzip.compress(json.dumps(o, ensure_ascii=False, separators=(',', ':')).encode(), 9, mtime=0)).decode())
def b64r(p): return json.loads(gzip.decompress(base64.b64decode(open(p).read())))
def fold(s):
    s = unicodedata.normalize('NFD', s); s = re.sub(r'[̀-ͯ​-‍]', '', s)
    return unicodedata.normalize('NFC', s).lower()
TOK = re.compile('[က-ဿၐ-႟]+|[^\\W\\d_]+', re.U)
meta = json.load(open(D + 'n-meta.json'))
scan = b64r(D + 'n-scan.txt')
U = json.load(open(sys.argv[2]))
# 1) NsyUni 158·159 빼기
OLD = ('IAPT NsyUni 158', 'IAPT NsyUni 159')
gone = 0
for k in range(meta['shards']):
    s = b64r(f'{D}n-s{k}.txt')
    js = {j for j, u in enumerate(s) if u and u[1] in OLD}
    if not js: continue
    # 빼는 문단의 글이 msy 글에 들어 있는지 표본 확인(빈칸·문장부호 빼고 30글자)
    allmsy = re.sub(r'[^က-ဪဿ]', '', ''.join(u[3] for u in U))
    miss = 0
    for j in js:
        t = re.sub(r'[^က-ဪဿ]', '', s[j][3])
        if t[:30] and t[:30] not in allmsy: miss += 1
    print(f'n-s{k}: 뺄 문단 {len(js)} (첫 30글자가 msy 글에 그대로 없는 것 {miss} — 오자 차이)')
    s = [u for j, u in enumerate(s) if j not in js]
    b64w(f'{D}n-s{k}.txt', s)
    if str(k) in scan['nsyu'] or (isinstance(scan['nsyu'], list) and k < len(scan['nsyu'])):
        key = str(k) if isinstance(scan['nsyu'], dict) else k
        if scan['nsyu'][key] is not None:
            scan['nsyu'][key] = [v for j, v in enumerate(scan['nsyu'][key]) if j not in js]
    meta['counts'][k] -= len(js); gone += len(js)
for b in OLD: meta['books'].pop(b, None)
meta['units'] -= gone
# 2) 새 조각·색인
sh = [[]]; size = 0
for u in U:
    b = len(json.dumps(u, ensure_ascii=False).encode())
    if size + b > 4e6 and sh[-1]: sh.append([]); size = 0
    sh[-1].append(u); size += b
base = meta['shards']; idx = collections.defaultdict(set)
for j, s in enumerate(sh):
    k = base + j; b64w(f'{D}n-s{k}.txt', s)
    for u in s:
        for t in set(TOK.findall(fold(' '.join(x for x in u if isinstance(x, str))))):
            if len(t) >= 2: idx[t].add(k)
gi = max(max(meta['pmap'].values()), max(x for v in meta['pmap2'].values() for x in v)) + 1
b64w(f'{D}n-i-{gi}.txt', {t: sorted(v) for t, v in idx.items()})
p2 = {p: list(v) for p, v in meta['pmap2'].items()}
for p in {t[:2] for t in idx}: p2.setdefault(p, []).append(gi)
meta['pmap2'] = dict(sorted(p2.items()))
meta['shards'] += len(sh); meta['units'] += len(U); meta['counts'] += [len(s) for s in sh]
for k, c in collections.Counter(u[1] for u in U).items(): meta['books'][k] = c
json.dump(meta, open(D + 'n-meta.json', 'w'), ensure_ascii=False)
# 3) 스캔 목록 — annya_nissaya 127~130 (본 사이트 nsy-scan과 같은 값)
NS = {'n:127': ['annya_nissaya', '127', 'မဟာစည် (ပ)', 21691529], 'n:128': ['annya_nissaya', '128', 'မဟာစည် (ဒု)', 24372666],
      'n:129': ['annya_nissaya', '129', 'မဟာစည် (တ)', 24505551], 'n:130': ['annya_nissaya', '130', 'မဟာစည် (စ)', 26877098]}
for k, v in NS.items(): scan['nsy'][k] = v; scan['A'][k] = '마하시 사야도 (Mahāsi Sayadaw)'
b64w(D + 'n-scan.txt', scan)
pr = json.load(open(D + 'nsy-print.json'))
pr.update({'n:127': [[1, 555, 53]], 'n:128': [[1, 612, 27]], 'n:129': [[1, 478, 25], [479, 480, 23], [481, 685, 21]], 'n:130': [[1, 689, 26]]})
json.dump(pr, open(D + 'nsy-print.json', 'w'), ensure_ascii=False)
print('뺀 문단', gone, '/ 새 조각', base, '~', base + len(sh) - 1, '색인', gi, '낱말', len(idx), '/ 문단 합', meta['units'])
