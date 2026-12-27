# 우리 교정판 대복주 닛사야 2권 → 곁 사이트 「닛사야 다른 판 검색」 (2026-12-28)

1권(`../mahatika_ed1/`)과 같은 방법. 다른 점만 적습니다.

1. 교정판 본문 `ed.pkl`: 비공개 저장소 pali-glossary-work `nsy-editions/mahatika-ed2/`에서 `setup.sh 28 52` → `assemble.py`.
2. `build_units_ed2.py ed.pkl u_ed2.json 옛015.json` — 1,092문단. 각주 309개(쪽을 넘어가는 각주는 쪽마다 나눔, 이어지는 몫에 「(앞 쪽에서 이어짐)」)·편집자 주 479개(머리줄 오식 13곳은 뺌). 원문 쪽 [N]의 잘못 찍힌 번호 5곳은 앞뒤 번호로, 빠진 번호는 쪽 머리줄 번호로 셈.
3. 옛 문단을 `archive/`에 보관한 뒤 `add_ed2.py <data 폴더> u_ed2.json` — n-s168·n-s169의 2권 자리만 바꾸고 색인 n-i-69·pmap2·books를 다시 만듦.
5. `replace_ed.py <data 폴더> <u_ed.json>` — 이미 실린 교정판 글을 고친 판으로 바꿀 때(2026-12-28 1권의 빠진 빈칸 8곳).
4. index.html: `ED`에 한 줄(바탕 입력본 번호·인쇄 연도 칸을 더함), 스캔 쪽 설명, 머리 안내, 일러두기.

**마지막에 `../mahatika_rom/add_rom.py`를 다시 돌릴 것** — 로마자 찾기 칸(u[10])을 넣고 색인을 다시 만듦(2026-12-28).
