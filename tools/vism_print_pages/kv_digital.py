"""스캔에 빠진 99문단(2권 인쇄 225~240, 3권 417~420)에 kelathavihara 디지털본 쪽을 붙인다 (2026-12-15).
입력: 디지털본 2·3권 PDF(kelathavihara.org/kv/wp-content/uploads/2010/07/Visuddhimaggain_Burmese-2.pdf,
Visuddhimagga__in_Burmese-3.pdf)를 `pdftotext -raw`로 뽑은 d2.txt·d3.txt, 곁 사이트 조각 n-s115·116.
글자층(WinTaungyi)은 프로젝트 claude/WinInnwa_유니코드_변환.py(pali-glossary-work nsy-editions/mahatika-34/wininnwa.py)의 conv()로 유니코드.
방법: 문단 글과 쪽 글을 자음 뼈대로 바꿔(prep.skel) 앞 40·뒤 40자음을 본문 쪽 창(2권 PDF 58~69, 3권 132~140)에서 rapidfuzz partial_ratio로 찾고,
둘 다 90 이상이면 그 쪽. 아니면(대부분 각주 — 디지털본은 각주를 책 끝에 모음) 책 전체에서 앞뒤 30자음을 찾아 그 쪽, 「책 끝 주석」 표시.
결과 u[12] = [권, 첫 쪽, 끝 쪽, 책 끝 주석이면 1] (kv_pages.json). 화면은 index.html kvTx·kvHtml.
쓰는 법: python3 kv_digital.py <d2.txt> <d3.txt> <n-s 폴더>  → kv_pages.json, n-s115·116.txt 다시 씀"""
import sys, json, gzip, base64
from rapidfuzz import fuzz
sys.path.insert(0, '.')
from wininnwa import conv
from prep import skel
d2, d3, sdir = sys.argv[1:4]
D = {}
for v, f in ((2, d2), (3, d3)):
    pages = open(f, encoding='utf-8').read().replace('̈', '¨').replace('́', '´').split('\f')
    D[v] = [skel(conv(p))[0] for p in pages]
W = {2: range(58, 70), 3: range(132, 141)}
out = {}; LS = {}
for s in (115, 116):
    L = json.loads(gzip.decompress(base64.b64decode(open(f'{sdir}/n-s{s}.txt').read().strip())))
    LS[s] = L
    for i, u in enumerate(L):
        if not (len(u) > 11 and isinstance(u[11], list) and '빠짐' in u[11][0]): continue
        v = u[11][1]; sk = skel(u[3])[0]
        def best(fr, rng): return max((fuzz.partial_ratio(fr, D[v][p-1]), p) for p in rng)
        h, t = best(sk[:40], W[v]), best(sk[-40:], W[v])
        if h[0] >= 90 and t[0] >= 90: out[f'{s}:{i}'] = [v, h[1], t[1], 0]
        else:
            a, b = best(sk[:30], range(1, len(D[v])+1)), best(sk[-30:], range(1, len(D[v])+1))
            out[f'{s}:{i}'] = [v, min(a[1], b[1]), max(a[1], b[1]), 1]
json.dump(out, open('kv_pages.json', 'w'))
for s, L in LS.items():
    for k, x in out.items():
        ss, i = map(int, k.split(':'))
        if ss == s:
            while len(L[i]) < 12: L[i].append(0)
            L[i] = L[i][:12] + [x]
    open(f'{sdir}/n-s{s}.txt', 'w').write(base64.b64encode(gzip.compress(json.dumps(L, ensure_ascii=False, separators=(',', ':')).encode(), mtime=0)).decode())
print(len(out))
