#!/usr/bin/env python3
"""닛사야 스캔 PDF 쪽을 글자로 읽어(OCR) 저장한다 — 닛사야 쪽수 교정용 원자료.

사용: python3 ocr_shard.py <manifest.json> <몫 번호> <출력 폴더> [--limit N]
  manifest.json 의 shard == 몫 번호 인 줄만 처리한다.
  출력: <출력 폴더>/<repo>/<file>.jsonl  한 줄에 {"p": PDF 쪽, "t": 읽은 글}
  이미 출력에 있는 쪽은 건너뛰므로 끊겨도 다시 돌리면 이어서 한다.
설정(2026-12-06 시험과 같음): pdftoppm 150dpi 흑백 → tesseract mya --psm 6 (tessdata_fast)
"""
import json, os, sys, subprocess, tempfile, time, urllib.request
from concurrent.futures import ThreadPoolExecutor

RAW = 'https://raw.githubusercontent.com/pndaza/{repo}/master/assets/books/pdf/{file}.pdf'

def fetch(repo, file, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return
    for i in range(5):
        try:
            subprocess.run(['curl', '-sSfL', '--retry', '3', '-o', dest + '.part', RAW.format(repo=repo, file=file)],
                           check=True, timeout=1800)
            os.replace(dest + '.part', dest)
            return
        except Exception as e:
            print('download retry', repo, file, e, flush=True); time.sleep(10 * (i + 1))
    raise RuntimeError(f'download failed {repo}/{file}')

def ocr_page(pdf, p, tmp):
    base = os.path.join(tmp, f'p{p}')
    subprocess.run(['pdftoppm', '-f', str(p), '-l', str(p), '-r', '150', '-gray', '-png', '-singlefile', pdf, base],
                   check=True, capture_output=True, timeout=300)
    r = subprocess.run(['tesseract', base + '.png', 'stdout', '-l', 'mya', '--psm', '6'],
                       capture_output=True, timeout=600, env=dict(os.environ, OMP_THREAD_LIMIT='1'))
    os.remove(base + '.png')
    if r.returncode != 0:
        raise RuntimeError(f'tesseract failed p{p}: {r.stderr.decode()[-300:]}')
    return r.stdout.decode('utf-8', 'replace')

def main():
    man, shard, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    limit = int(sys.argv[sys.argv.index('--limit') + 1]) if '--limit' in sys.argv else None
    jobs = [m for m in json.load(open(man)) if m['shard'] == shard]
    total = sum(m['to'] - m['from'] + 1 for m in jobs)
    workers = os.cpu_count() or 2
    print(f'shard {shard}: {len(jobs)} pieces, {total} pages, {workers} workers', flush=True)
    done_n = 0; t0 = time.time()
    pdfdir = os.path.join(out, '_pdf'); os.makedirs(pdfdir, exist_ok=True)
    for m in jobs:
        repo, file = m['repo'], m['file']
        od = os.path.join(out, repo); os.makedirs(od, exist_ok=True)
        of = os.path.join(od, f'{file}.jsonl')
        have = set()
        if os.path.exists(of):
            for l in open(of, encoding='utf-8'):
                try: have.add(json.loads(l)['p'])
                except Exception: pass
        todo = [p for p in range(m['from'], m['to'] + 1) if p not in have]
        done_n += (m['to'] - m['from'] + 1) - len(todo)
        if limit is not None:
            todo = todo[:max(0, limit - done_n)]
        if not todo:
            continue
        pdf = os.path.join(pdfdir, f'{repo}_{file}.pdf'); fetch(repo, file, pdf)
        with tempfile.TemporaryDirectory() as tmp, open(of, 'a', encoding='utf-8') as fo, \
                ThreadPoolExecutor(workers) as ex:
            for i in range(0, len(todo), workers * 4):
                batch = todo[i:i + workers * 4]
                for p, t in zip(batch, ex.map(lambda q: ocr_page(pdf, q, tmp), batch)):
                    fo.write(json.dumps({'p': p, 't': t}, ensure_ascii=False) + '\n')
                fo.flush()
                done_n += len(batch)
                el = time.time() - t0
                print(f'{repo}/{file} {batch[-1]}/{m["to"]}  done {done_n}/{total}  {el/60:.1f} min', flush=True)
        # 이 PDF 범위를 다 읽었으면 PDF 파일은 지운다(공간 절약). 다른 몫 조각이 같은 PDF를 쓸 수도 있으나 그때는 다시 받는다.
        if not limit:
            try: os.remove(pdf)
            except OSError: pass
        if limit is not None and done_n >= limit:
            break
    print(f'finished shard {shard}: {done_n}/{total} pages, {(time.time()-t0)/60:.1f} min', flush=True)

main()
