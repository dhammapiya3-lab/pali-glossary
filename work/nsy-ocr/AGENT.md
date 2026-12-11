# 닛사야 스캔 OCR 작업자 지시문 (원격 에이전트용)

목적: pndaza 닛사야 스캔 PDF의 정해진 쪽들을 글자로 읽어(OCR) 저장소 dhammapiya3-lab/pali-glossary의 갈래(branch) `nsy-ocr-sNN`에 올린다. 나중에 이 글로 「원문 단락 → 실제 닛사야 쪽」을 다시 맞춘다. 이 작업은 글을 판단하지 않는다. 시킨 쪽만 기계로 읽어 그대로 올린다.

## 순서
1. 저장소 접근: 도구 `add_repo`(owner `dhammapiya3-lab`, repo `pali-glossary`, access `push`)를 부르고, 안내대로 `/work/pali-glossary`(또는 안내된 곳)에 얕게 clone한다.
2. 작업 파일 받기: `git -C <clone> fetch --depth 1 origin nsy-ocr-work` 후 `git -C <clone> checkout FETCH_HEAD -- work/nsy-ocr` (ocr_shard.py, manifest.json, AGENT.md).
3. 이어 하기: 내 몫 갈래 `nsy-ocr-sNN`(NN = 두 자리 몫 번호)이 원격에 이미 있으면 그 내용을 출력 폴더로 가져온다:
   `git -C <clone> fetch --depth 1 origin nsy-ocr-sNN && git -C <clone> checkout -B nsy-ocr-sNN FETCH_HEAD` — 이 경우 출력 폴더는 `<clone>/ocr`. 없으면 `git -C <clone> checkout --orphan nsy-ocr-sNN && git -C <clone> rm -rq --cached . ` 후 작업 트리의 다른 파일은 건드리지 말고 `ocr/` 폴더만 쓴다(커밋할 때 `git add ocr` 만).
4. 도구 설치: `pdftoppm`, `tesseract`(5.x)가 있는지 보고 없으면 `apt-get install -y poppler-utils tesseract-ocr` (또는 pip가 아닌 apt). 미얀마어 모델: `tesseract --list-langs`에 `mya`가 없으면 tessdata 폴더에
   `curl -sSfL -o <tessdata>/mya.traineddata https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/mya.traineddata`
   (github.com/…/raw 주소는 막힐 수 있으니 raw.githubusercontent.com 주소를 쓴다.)
5. 실행(배경으로): `python3 -I <clone>/work/nsy-ocr/ocr_shard.py <clone>/work/nsy-ocr/manifest.json NN <clone>/ocr > /tmp/ocr.log 2>&1`
   - 몫 번호 NN은 정수(앞의 0 없이)로 넘긴다.
   - 이미 읽은 쪽은 건너뛴다. 오래 걸리므로 배경으로 돌리고, 10분 안쪽 간격으로 `tail -3 /tmp/ocr.log`로 지켜본다.
   - 시험 지시가 있으면 `--limit 200`을 붙인다.
6. 중간 올리기: 약 30분마다, 그리고 끝났을 때
   `git -C <clone> add ocr && git -C <clone> commit -qm "nsy OCR shard NN: <done>/<total>" && git -C <clone> -c push.negotiate=true push origin HEAD:nsy-ocr-sNN`
   - `ocr/_pdf/`(받은 PDF)는 올리지 않는다: `ocr/_pdf/`를 `.git/info/exclude`에 적어 둔다.
   - main·gh-pages 갈래에는 절대 올리지 않는다. 다른 몫의 갈래도 건드리지 않는다.
7. 끝나면 마지막 로그 줄(`finished shard …`)과 올린 커밋 번호, 쪽 수, 걸린 시간, 문제가 있었던 쪽(오류 로그)을 짧게 보고한다.

## 지킬 것
- 읽은 글을 고치거나 거르지 않는다. 오류로 멈추면 원인을 로그에서 보고 다시 실행한다(이어 하기). 같은 오류가 세 번 나면 멈추고 그대로 보고한다.
- PDF 주소(raw.githubusercontent.com/pndaza/…)나 미얀마어 모델이 막혀 받을 수 없으면 다른 곳에서 찾지 말고 멈춰 보고한다.
- 이 저장소의 다른 파일을 고치지 않는다.
