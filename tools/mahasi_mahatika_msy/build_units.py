"""마하시 사야도 『청정도론 대복주석서 닛사야』 msy 014~017 유니코드 변환 글 → 곁 사이트 문단 (2026-12-15)
입력: m014~m017.txt(Drive msy 복주석서 폴더의 「…__유니코드 변환.txt」), 158.txt·159.txt(IAPT d2a90ca bio/NsyUni),
      pagemap.tsv(프로젝트 문서 claude/마하시대복주닛사야_스캔입력본쪽맞춤_2026-12-15.tsv)
방법: ① msy 글에서 쪽 머리줄(Word본 쪽 번호)을 빼고 ② 자음 뼈대(자음·독립모음만)로 NsyUni와 24글자 유일 조각 사슬 + 사이 difflib로 맞춤
③ msy 줄바꿈 자리는 NsyUni 같은 자리에 띄어쓰기·~·၊ 등이 있으면 빈칸, 없으면 붙임 ④ 900글자 안팎(။ 뒤)으로 문단
⑤ 문단 첫 글자 → NsyUni 글자 위치 → 쪽 맞춤표로 annya 127~130 PDF 쪽·인쇄 쪽, NsyUni [N] 표시로 대복주석서 미얀마판 쪽
출력: u_mh.json (곁 사이트 문단 꼴), check_mh.tsv(문단마다 맞춤 근거)"""
import re, json, bisect, difflib, collections
D = '/home/claude/mh/'
VOL = {'014': ('127', '158'), '015': ('128', '158'), '016': ('129', '159'), '017': ('130', '159')}
TITLE = {'014': 'ဝိသုဒ္ဓိမဂ္ဂမဟာဋီကာနိဿယ (ပ)', '015': 'ဝိသုဒ္ဓိမဂ္ဂမဟာဋီကာနိဿယ (ဒု)',
         '016': 'ဝိသုဒ္ဓိမဂ္ဂမဟာဋီကာနိဿယ (တ)', '017': 'ဝိသုဒ္ဓိမဂ္ဂမဟာဋီကာနိဿယ (စ)'}
FIX130 = {243: 1519746, 252: 1526780, 256: 1530051}   # 그림 확인으로 고친 값(판본정보 3절 13:3x)
PR = {'127': [[1, 555, 53]], '128': [[1, 612, 27]], '129': [[1, 478, 25], [479, 480, 23], [481, 685, 21]], '130': [[1, 689, 26]]}
MD = '၀၁၂၃၄၅၆၇၈၉'
def skel_ok(c): return 'က' <= c <= 'အ' or 'ဣ' <= c <= 'ဪ' or c == 'ဿ'

def load_msy(v):
    s = open(f'{D}m{v}.txt', encoding='utf-8').read()
    s = s[s.find('=== PDF'):]
    lines = []
    for pg in re.split(r'=== PDF (\d+)쪽 ===\n', s)[1:]:
        pass
    parts = re.split(r'=== PDF (\d+)쪽 ===\n', s)
    for i in range(1, len(parts), 2):
        body = parts[i + 1].split('\n')[1:]          # 첫 줄 = 쪽 머리(책 이름·Word본 쪽 번호)
        for l in body:
            l = l.replace('Ä', '').replace('¼', '').rstrip()
            if l.strip(): lines.append((int(parts[i]), l.strip()))
    return lines

def skel(s):
    idx = [i for i, c in enumerate(s) if skel_ok(c)]
    return ''.join(s[i] for i in idx), idx

def align(a, b, k=24):
    """a, b 뼈대 → a 위치마다 b 위치(맞지 않으면 앞뒤로 메움)"""
    ca = collections.Counter(a[i:i + k] for i in range(len(a) - k + 1))
    cb = collections.defaultdict(list)
    for i in range(len(b) - k + 1): cb[b[i:i + k]].append(i)
    pairs = [(i, cb[a[i:i + k]][0]) for i in range(0, len(a) - k + 1) if ca[a[i:i + k]] == 1 and len(cb.get(a[i:i + k], ())) == 1]
    # 가장 긴 증가 사슬
    tails, prev, tidx = [], [-1] * len(pairs), []
    for n, (i, j) in enumerate(pairs):
        p = bisect.bisect_left(tails, j)
        if p == len(tails): tails.append(j); tidx.append(n)
        else: tails[p] = j; tidx[p] = n
        prev[n] = tidx[p - 1] if p else -1
    ch, n = [], tidx[-1]
    while n >= 0: ch.append(pairs[n]); n = prev[n]
    ch.reverse()
    m = [-1] * len(a)
    anchors = [(0, 0)] + ch + [(len(a), len(b))]
    for (i0, j0), (i1, j1) in zip(anchors, anchors[1:]):
        if i1 <= i0 or j1 < j0: continue
        sa, sb = a[i0:i1], b[j0:j1]
        if sa == sb[:len(sa)] and len(sa) == len(sb):
            for t in range(len(sa)): m[i0 + t] = j0 + t
            continue
        for bl in difflib.SequenceMatcher(None, sa, sb, autojunk=False).get_matching_blocks():
            for t in range(bl.size): m[i0 + bl.a + t] = j0 + bl.b + t
    # 메우기: 앞쪽 맞은 값 + 1
    last = 0
    for i in range(len(m)):
        if m[i] < 0: m[i] = last
        else: last = m[i]
    return m, len(ch)

pm = collections.defaultdict(list)       # NsyUni 파일 → [(시작위치, 책, PDF)]
for row in open(D + 'pagemap.tsv', encoding='utf-8'):
    c = row.rstrip('\n').split('\t')
    if row.startswith('#') or c[0] == '책' or len(c) < 5 or not c[4]: continue
    pos = int(c[4])
    if c[0] == '130' and int(c[1]) in FIX130: pos = FIX130[int(c[1])]
    pm[c[3]].append((pos, c[0], int(c[1])))
for f in pm: pm[f].sort()

def printed(book, pdf):
    for a, b, d in PR[book]:
        if a <= pdf <= b: return pdf - d
    return 0

U, CHK = [], []
for f, vols in (('158', ['014', '015']), ('159', ['016', '017'])):
    nraw = open(f'{D}{f}.txt', encoding='utf-8').read()
    nsk, nidx = skel(nraw)
    marks = [(m.start(), m.group(1)) for m in re.finditer(r'\[([၀-၉ဝ]+)\]', nraw)]
    mpos = [p for p, _ in marks]
    mval = [int(''.join(str(MD.index(c)) if c in MD else '0' for c in x)) for _, x in marks]
    for i in range(1, len(mval) - 1):     # 입력본 [N] 잘못 친 곳(예 231 → 322 → 233): 앞뒤가 이어지면 앞 + 1로
        a, b, c = mval[i - 1], mval[i], mval[i + 1]
        if b not in (a, a + 1) and c in (a + 1, a + 2): mval[i] = a + 1
    # 두 권을 이어서 맞춤
    L = []
    for v in vols: L += [(v, p, l) for p, l in load_msy(v)]
    joined, lstart = '', []
    for v, p, l in L: lstart.append(len(joined)); joined += l + '\n'
    msk, midx = skel(joined)
    m, na = align(msk, nsk)
    print(f, '뼈대', len(msk), len(nsk), '닻', na)
    rawpos = lambda ci: nidx[m[min(bisect.bisect_left(midx, ci), len(m) - 1)]]   # msy 글자 → NsyUni 글자 위치
    # 줄 잇기
    text = {v: '' for v in vols}; origin = {v: [] for v in vols}   # origin: (vol 글 위치, joined 위치)
    for n, (v, p, l) in enumerate(L):
        t = text[v]
        if t:
            q = rawpos(lstart[n])
            k = bisect.bisect_left(midx, lstart[n])
            q0 = nidx[m[k - 1]] if k > 0 else 0
            gap = nraw[q0 + 1:q]
            sp = bool(re.search(r'[\s~၊။\-,()=/]', gap)) or t.endswith(('။', '၊', ')', '»'))
            t += ' ' if sp else ''
        origin[v].append((len(t), lstart[n]))
        text[v] = t + l
    for v in vols:
        t = re.sub(r' {2,}', ' ', text[v])
        book = VOL[v][0]
        # 문단 나누기
        cuts, start = [], 0
        for mm in re.finditer(r'။ ', t):
            e = mm.end()
            if e - start >= 900: cuts.append((start, e)); start = e
        cuts.append((start, len(t)))
        if len(cuts) > 1 and cuts[-1][1] - cuts[-1][0] < 300: cuts[-2] = (cuts[-2][0], cuts[-1][1]); cuts.pop()
        ol = [o for o, _ in origin[v]]
        rows = [r for r in pm[f] if r[1] == book]
        rpos = [r[0] for r in rows]
        for i, (a, b) in enumerate(cuts):
            seg = t[a:b].strip()
            k = bisect.bisect_right(ol, a) - 1
            jpos = origin[v][k][1] + (a - origin[v][k][0])
            q = rawpos(jpos)
            r = bisect.bisect_right(rpos, q) - 1
            if r < 0: r = 0
            pdf = rows[r][2]; pp = printed(book, pdf)
            mi = bisect.bisect_right(mpos, q) - 1
            src = mval[mi] if mi >= 0 else 0
            o = '_'.join('-'.join(map(str, x)) for x in PR[book])
            U.append([TITLE[v], f'msy-elibrary {v}', str(i + 1), seg, '', 'msy', '', src, '', [f'n:{book}', pdf, pp, 1, o]])
            CHK.append([v, i + 1, a, q, book, pdf, pp, src, nraw[q:q + 30].replace('\n', ' '), seg[:30]])
        print(v, '문단', len(cuts), '글자', len(t))
json.dump(U, open(D + 'u_mh.json', 'w'), ensure_ascii=False)
with open(D + 'check_mh.tsv', 'w') as w:
    w.write('권\t문단\t글위치\tNsyUni위치\t스캔\tPDF\t인쇄\t원문쪽\tNsyUni 그 자리\tmsy 문단 첫머리\n')
    for c in CHK: w.write('\t'.join(map(str, c)) + '\n')
print('합', len(U))
