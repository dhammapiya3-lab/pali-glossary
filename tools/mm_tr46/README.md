# 성전 미얀마어 번역 46권 → 곁 사이트 (2026-12-15)
차례로 실행(`python3 -I`):
1. `build46.py <sayadawtejinda/tipitaka data(abed0b1)> <eb387ca^의 지운 21권 폴더> <pndaza/tipitaka_myanmar_cross_plaform assets/books(6d3cda4)> <pali-glossary-work mm-translations/compare-3/판정_전체.tsv> tr46.jsonl`
   — 원 저장소 글 바탕. 위방가(07_abhidhamma_02): 원 저장소에서 465단락 「(၉) သနိဒဿနဒုက်」 다음 ~ 547 바로 앞 문단 사이가 빠지고 뒤쪽 글 33문단이 잘못 들어가 있어, 그 33문단을 빼고 pndaza 글 916문단을 넣음(u[4]=「pndaza에서 보충」). 판정표의 「W·T 틀림」(ရ→၇ 19곳)은 pndaza 글로, 「P·T 틀림」(위키에만 고친 34곳)은 위키문헌 글로 고침(u[4]에 표시).
2. `pages46.py tr46.jsonl <원 저장소 data/mm_split> <abh02m 단락→M쪽 json(VRI romn/abh02m.mul.xml에서)> tr46p.jsonl` — 문단마다 빠알리 책(u[8])·쪽(u[7]). mm_split 글에 앞에서부터 차례로 맞춤.
3. `add46.py <곁 사이트 data/> tr46p.jsonl` — 같은 쪽 닛사야(u[10]), 새 조각 n-s132~163, 새 색인 n-i-51~66(앞 두 글자 묶음별), n-meta `trShards`(번역본만 든 조각), n-scan nsyu.
4. `edit_index.py <index.html>` — TRB·PBN·TRC 표, 결과를 닛사야/번역본 두 칸으로 나눔, 일러두기.
