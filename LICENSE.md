# 라이선스

이 저장소에는 **이 프로젝트가 새로 만든 것**과 **다른 사람(저자·출판사·기관)이 권리를 가진 원문 자료**가 함께 들어 있습니다. 둘은 라이선스가 다릅니다.

> 개념정의 파일 등 이 프로젝트에서 새롭게 기여한 내용은 모두 CC BY-NC-SA 4.0 라이선스에 따라 제공됩니다. 원문 텍스트의 권리는 해당 저자와 출판사의 소유이며 각각의 라이선스에 따릅니다.

## 1. 이 프로젝트가 새로 기여한 내용 — CC BY-NC-SA 4.0

[크리에이티브 커먼즈 저작자표시-비영리-동일조건변경허락 4.0 국제](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko) (전문: https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.ko)

해당하는 것:
- 빠알리 용어 개념정의(`data/concepts-*.txt`의 본문, 일러두기)
- 표제어 철자 교정·합치기·다른 판본 표기 표(`tools/build_concepts.py`의 FIX·ALTV·ALTG 등)
- 근거자료 목록, 닛사야 목록·저자 판독, 인용 원칙 등 사이트에 실린 설명
- 사이트 화면과 프로그램(`index.html`), 자료 변환 도구(`tools/`)
- 원문 자료를 검색용으로 나누고 묶은 구성(색인·조각 구조)

조건 요약: 출처를 밝히면 자유롭게 복제·배포·변경할 수 있습니다. 단, **영리 목적으로 쓸 수 없고**, 바꿔 만든 것도 **같은 라이선스**로 내야 합니다.

## 2. 원문 자료 — 각 권리자의 조건에 따름

아래 자료의 권리는 각 저자·출판사·기관에 있습니다. 이 저장소는 그 권리를 넘겨받거나 새 라이선스를 붙이지 않습니다. 쓰실 때는 각 원 출처의 조건을 확인해 주세요.

| 자료 | 이 저장소의 위치 | 원 출처 | 권리·조건 |
|---|---|---|---|
| 6차 결집본(Chaṭṭha Saṅgāyana) 빠알리 원문 — 성전·주석서·복주석서·añña | `data/vri/` | Vipassana Research Institute(VRI), GitHub `VipassanaTech/tipitaka-xml` | VRI. 근거자료 목록에 적은 조건: 비상업적 이용, VRI 출처 표기 |
| 미얀마어 삼장사전(Tipiṭaka Pāḷi-Myanmar Abhidhān) | `data/abd/` | 텍스트판 `tipi_mm_abhidhan.db`, 색인 `pndaza/tipitaka_abidan`, 일부 권 `bthar-mx/tipitaka-abhidhana` | 사전 편찬·발행처와 각 디지털판 제공자 |
| 닛사야 텍스트(OCR본) | `data/nsy/` | `epitaka_my_nissaya.db`; 스캔판 `pndaza/pali_nissaya_new`·`attha_nissaya_new`·`tika_nissaya_new`(원자료: Buddha Setaman 앱) | 각 닛사야 저자·출판처와 디지털판 제공자 |
| 삼장사전 원본 쪽 이미지(화면에서 불러오기만 함, 저장소에 넣지 않음) 및 표제어–쪽 대응 | `data/abd/abd-pages.txt`(쪽 번호만) | `abhidhana-img.buddha-dhamma.net`, 색인 `bthar-mx/tipitaka-abhidhana` ocr/*/articles.jsonl | 스캔: 사전 권리자·스캔 제공자(Tipiṭaka Abidan 앱, Pn Daza). 색인 구조: IEBH/BTHAR, CC BY-SA 4.0 |
| 우리 교정판 대복주 닛사야 1권(2026-12-24) | `nsy-iapt-site/data/n-s168.txt`(990문단), 바꾸기 전 입력본은 `archive/` | 마하시 사야도 『위숫디막가 마하띠까 닛사야』 1권(1966년 인쇄본) — 스캔 `pndaza/annya_nissaya` 127, 바탕 입력본 Masoeyein e-library 복주석서 닛사야 014번 | 원문: 저자·출판사, 스캔·입력본: 각 제공자. 각각의 라이선스에 따릅니다 |
| 우리 교정판 대복주 닛사야 2권(2026-12-28) | `nsy-iapt-site/data/n-s168.txt`·`n-s169.txt`(1,092문단), 바꾸기 전 입력본은 `archive/` | 마하시 사야도 『위숫디막가 마하띠까 닛사야』 2권(1967년 인쇄본) — 스캔 `pndaza/annya_nissaya` 128, 바탕 입력본 Masoeyein e-library 복주석서 닛사야 015번 | 원문: 저자·출판사, 스캔·입력본: 각 제공자. 각각의 라이선스에 따릅니다 |
| 닛사야 스캔본 쪽 대응(화면에서 PDF로 링크만 걸고, PDF는 저장소에 넣지 않음) | `data/nsy/nsy-scan.txt`(쪽 번호·파일 이름·크기만) | `pndaza/pali_nissaya_new`·`attha_nissaya_new`·`tika_nissaya_new`의 assets/database/*_nsy.db(pali_nsy_page_map, nsy_books) | 스캔·PDF: 각 닛사야 출판·스캔 제공자(앱 제작 Pn Daza). 쪽 대응표의 원 라이선스는 저장소에 명시 없음 — 링크·쪽 번호만 씀 | — 2026-12-15부터 링크는 우리 사본(fork) `dhammapiya3-lab/pali_nissaya_new`·`attha_nissaya_new`·`tika_nissaya_new`(Pn Daza 스님 허락), 『뻬따꼬빠데사』 선명한 스캔은 그 사본의 `extra/petakopadesa_mohti/`(palimyanmarpitaka 블로그 댓글 공유 스캔). añña 문헌 닛사야(청정도론 대복주석서의 마하시 사야도 닛사야 127~130 등 46권)는 `pndaza/annya_nissaya`의 assets/database/annya_nsy.db 대응표(우리 사본 `dhammapiya3-lab/annya_nissaya`, 갈래 main)
| 모티 판 닛사야 스캔 쪽 대응(링크만) | `data/nsy/nsy-scan.txt`의 `y:` 키, 곁 사이트 문단의 「이 판의 스캔」(`m:` 키) | Masoeyein e-library(msy-elibrary)에 공개된 모티 판 빠알리 닛사야 스캔 54권(53권 + 빳타나 1권 p137) — 우리 사본 `dhammapiya3-lab/msy_mohti_nissaya`(2026-12-15). 같은 사본의 p064a·p064b는 앙굿따라 모티 판 1권으로 pndaza 스님께 받은 스캔(공개·링크 사용 허락, 크기 때문에 두 파일로 나눔). 스캔의 권리는 원 출판·스캔 제공자. 쪽 대응은 우리가 만든 것(CC BY-NC-SA 4.0), 도구 `tools/msy_mohti/` |
| 닛사야 PDF 모음·한글 목록표(링크만, 2027-01-02) | 사이트 「닛사야 목록」·「일러두기」·화면 맨 아래의 링크 | 구글드라이브 「닛사야」 폴더 https://drive.google.com/drive/folders/1KMJFFBTjUqsCacSRpPrUjwWBWY4C5veS?usp=sharing (받은 곳은 폴더마다 출처.txt), 시트 「닛사야 한글 목록표」 https://docs.google.com/spreadsheets/d/1jwonwvQrebHBLeMgWlsAHLgXfEpZof-cQS5LsOUzksA/edit?usp=sharing | 책·스캔본은 각 저자·출판처와 제공자. 목록표는 새로 기여한 내용(CC BY-NC-SA 4.0) |
| PDF 쪽 그리기(닛사야 쪽 보기 화면 nsy-view.html) | `vendor/pdfjs/` (pdf.min.mjs·pdf.worker.min.mjs 4.10.38, 고치지 않음) | npm `pdfjs-dist` (Mozilla pdf.js) | Apache License 2.0 — `vendor/pdfjs/LICENSE` |
| 글자 읽기(닛사야 쪽 보기 화면의 낱말 표시·구역 번역) | `vendor/tesseract/`(tesseract.js 5.1.1, tesseract.js-core 5.1.1 lstm 판), `vendor/tessdata/mya.traineddata.gz` | npm `tesseract.js`·`tesseract.js-core`, GitHub `tesseract-ocr/tessdata_fast` mya.traineddata(gzip으로만 압축) | Apache License 2.0 — `vendor/tesseract/LICENSE.md` (tessdata_fast도 Apache-2.0) |
| 주석서·복주석서 용어 찾기 목록(표제와 그 위치) — Digital Pāli Reader의 Aṭṭhakathā/Ṭīkā Term Finder | `data/atf/` (위치는 `data/vri/` 단락 번호로 바꿔 실음) | GitHub `digitalpalireader/digitalpalireader`의 `_dprhtml/js/attlist.js`·`tiklist.js` | Digital Pāli Reader, CC BY-NC-SA 4.0 (이 프로젝트와 같은 라이선스) |
| 굵은 글씨 정의(주석서 풀이 모아보기의 「CST 굵은 글씨」) | `data/dpd-bold/` (DPD 사전 표제·출처·위치), `data/bold/` (표제·VRI 단락 순번만) | Digital Pāḷi Dictionary(DPD, digitalpalidictionary.github.io, Bodhirasa Bhikkhu)가 내려받기로 공개한 「CST Bold Definitions」 MDict 사전(369,147항목)을 `tools/dpd_bold_parse.py`로 읽고 `tools/dpd_bold_locate.py`로 이 사이트의 VRI 단락에 연결(367,719항목 연결, 1,428항목은 DPD의 글·위치 그대로) | DPD: CC BY-NC-SA 4.0 (출처 표기). 원문: VRI |
| 원문 검색 「다른 철자」 목록 | `data/var/dpd-var.json` (철자 짝 959개) | DPD 저장소(github.com/digitalpalidictionary/dpd-db) db/backup_tsv 표제어 TSV의 variant·var_phonetic·var_text 칸에서 겹자음/홑자음·vy/by만 다른 철자를 `tools/dpd_var_build.py`로 뽑음 | DPD: CC BY-NC-SA 4.0 (출처 표기) |
| 주석서 풀이 통합 자료 | `glosses/`(TSV·ZIP·검토 기록), `data/ti-own/` | DPR 목록 + DPD 「CST Bold Definitions」 + 이 사이트의 자체 추출(두 자료에 없는 풀이를 AI가 엄격한 기준으로 검토해 진짜 풀이만 남김) | 통합·검토: CC BY-NC-SA 4.0. 원문 VRI, DPR·DPD 각 라이선스(둘 다 CC BY-NC-SA 4.0) |
| 출판사 번역어 — 초기불전연구원·한국빠알리성전협회 | 개념정의의 「출판사 번역어」 줄 | 각 책 뒤 색인 | 각 출판사 |
| 출판사 번역어 — 불방일·고요한소리 | 개념정의의 「출판사 번역어」 줄 | 각 출판사에서 제공받은 용어집 | 각 출판사 |
| 개념정의 안의 인용문(주석서·닛사야·사전 문장) | `data/concepts-*.txt` | 위 원문 자료 | 인용한 원문의 권리자 |

- 출판사 번역어는 각 출판사 표기 그대로 실었습니다(입력 과정의 흔적 정리와 번역어 번호 빼기만 예외).
- 위 표의 "권리·조건"은 이 프로젝트가 확인해 적은 범위입니다. 각 출처가 정한 정확한 조건은 원 출처에서 확인해야 합니다.

## 3. 이 저장소를 쓸 때 출처 표기 예

> 빠알리 용어집 근거자료 (https://github.com/dhammapiya3-lab/…), CC BY-NC-SA 4.0. 원문 텍스트의 권리는 해당 저자와 출판사에 있습니다.
