# 마하시 사야도 『청정도론 미얀마어 번역』 — 곁 사이트 문단에 인쇄본 쪽 붙이기 (2026-12-15)

곁 사이트(nsy-iapt-site) 조각 n-s114~117의 번역 문단(10,887)에 `u[11] = [표시 글, 권, PDF 쪽(스캔에 빠진 쪽이면 null)]`을 더한다. 화면은 index.html `prHtml`·`prPg`.

- 입력본: sayadawtejinda/tipitaka 022dede `data/08_visuddhimagga_00~04.html` (tools/vism_mahasi_units.py와 같은 문단 규칙).
- 쪽 맞춤 표: 비공개 작업 저장소 pali-glossary-work `vism-mahasi/scan-v4/v4_pages.tsv`, `scan-v123/v1~v3_pages.tsv` (스캔 전 쪽 tesseract 판독 ↔ 입력본 글자 위치; 글자 위치 = 태그를 뺀 글의 파이썬 글자 번호).
- 스캔: dhammadownload.com `File-Library/MahasiSayadawUSobhanaMahathera/MahasiSayadaw-WeatThoadDeatMeg-{Part5-1972,Part2-1974,Part3-1974,Part4-1971}.pdf` (1~4권).

순서: `map.py`(문단마다 입력본 글자 위치 — 사이트 문단 글과 10,887개 모두 같음 확인) → `pages.py`(쪽 표로 첫·끝 쪽; 순서 어긋남 줄·본문 밖 줄 뺌; 스캔에 빠진 쪽 2권 인쇄 225~240·3권 417~420은 글 길이로 어림) → `refine.py`(판독 글 4글자 조각으로 표의 쪽과 앞뒤 쪽을 견줘, 표의 쪽보다 옆 쪽이 뚜렷이 맞는 316문단만 고침; 60글자 미만 문단은 표대로) → `check.py`(표본 대조).

결과: 표시 10,886문단(1권 첫 제목 줄 1개는 없음), 스캔에 빠진 쪽 99문단. 표만 쓴 단계에서 표본 475문단 중 451이 판독 글과 같은 쪽, 21이 ±1. 그림 확인: 1권 PDF 306(인쇄 152 — refine으로 고친 곳)·PDF 160(인쇄 6). 서문·머리글(1권 PDF 8~137, 3권 PDF 7~47)은 글자 쪽 번호라 PDF 쪽만 적음.
