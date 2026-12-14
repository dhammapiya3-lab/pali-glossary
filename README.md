# 빠알리 용어집 근거자료

빠알리 용어의 **개념정의**와 그 근거 자료(6차 결집본 빠알리 원문, 미얀마어 삼장사전, 닛사야)를 함께 찾아보는 검색 사이트의 원본 저장소입니다.

- 운영 중인 사이트(Claude 아티팩트): https://claude.ai/artifact/W2ahQ8R1NJsYRGYqPXU2UN
- 개념정의 표제어: 5,126어 (원본 5,215어, 2026-12-14 기준 — `data/build-info.json`)
- 출판사 번역어: 초기불전연구원 · 한국빠알리성전협회 · 불방일 · 고요한소리

## 문서
- **[MANUAL.md](MANUAL.md)** — 사이트 구조, 그대로 띄우는 방법, AI에게 다시 만들게 하는 방법, 자료 다시 만들기, 다른 언어로 만들기
- **[LICENSE.md](LICENSE.md)** — 라이선스 정리

## 바로 보기
- GitHub Pages를 켜면(Settings → Pages → main, /(root)) 이 저장소 그대로 사이트가 열립니다.
- 내 컴퓨터: 이 폴더에서 `python3 -m http.server 8000` 실행 후 http://localhost:8000
- 「Claude에게 바로 묻기」·질문 기록(계정 저장)·자료 내려받기는 claude.ai 안에서만 동작합니다. 다른 곳에서는 다른 AI에 붙여 넣을 자료 복사 방식으로 바뀝니다.

## 곁 사이트: 닛사야 다른 판 검색 (2026-12-14, 12-14 밤 이름 바꿈 — 옛 이름 「닛사야 입력본 검색」)
- claude.ai: https://claude.ai/artifact/AGwQv9imi4KWG28GFCZjMG · 이 저장소 사본: [nsy-iapt-site/](nsy-iapt-site/) (GitHub Pages: https://dhammapiya3-lab.github.io/pali-glossary/nsy-iapt-site/)
- 나누는 기준: 원문·사전과 이 프로젝트가 만들거나 확인한 자료, wikipali 닛사야 글(본 사이트 「닛사야 텍스트 (wikipali)」)은 본 사이트에, 그 밖의 다른 판 닛사야 글은 본 사이트에 없는 것만 곁 사이트에. 같은 글은 한 곳에만. 본 사이트 원문 검색의 닛사야 결과 위 「다른 판 닛사야에서도 찾기 ↗」로 넘어감(검색어는 클립보드로).
- 본 사이트가 claude.ai 한 판 한도(256MB)에 거의 차서 따로 둔 사이트. IAPT [Digital Nissaya](https://github.com/iapt-platform/digital-nissaya)(커밋 d2a90ca) 입력본(NsyUni·palimyanmarpitaka 기본본) 가운데 본 사이트 닛사야 텍스트에 없는 글 96,639문단.
- 만드는 도구: `tools/nsy_iapt_units.py`(문단 만들기·판 고르기·이미 있는 글 거르기) → `tools/nsy_iapt_site.py`(곁 사이트 자료). `tools/nsy_add_shards.py`는 본 사이트 자료에 덧붙이는 도구(용량이 나면 쓸 수 있음, 지금은 쓰지 않음).

## 업데이트
개념정의 원본(Google Drive)이 바뀌면 매일 새벽 자동으로 사이트와 이 저장소가 함께 갱신됩니다. 사이트 화면을 고칠 때도 이 저장소에 함께 올립니다.

## 라이선스
개념정의 파일 등 이 프로젝트에서 새롭게 기여한 내용은 모두 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko) 라이선스에 따라 제공됩니다. 원문 텍스트의 권리는 해당 저자와 출판사의 소유이며 각각의 라이선스에 따릅니다.
