# 작업: 굵은 글씨 구절이 「진짜 풀이」인지 엄격하게 판정하고 바른 표제를 정하기

입력 /home/claude/b26/batch/cNN.tsv 각 줄(탭 구분 4칸): id ⇥ 지금 표제(원문에서 굵은 글씨였던 말) ⇥ 책 ⇥ 구절(그 굵은 글씨부터 문장 끝까지, 6차 결집본 원문)

질문: **이 구절이 어떤 빠알리 낱말(또는 구)의 뜻을 풀이하는 사전적 정의인가?** — 동의어로 바꿔 말함, 뜻 설명, 「…ti attho」「…ti vuttaṃ hoti(뜻을 밝힐 때)」「vuccati」「nāma」로 뜻을 밝힘, 어원 풀이(nirvacana) 등.

## Y (남김) — 확실할 때만
- 예: 「Parittanti suppasarāvamattaṃ.」「Saranti etāya … sati.」(어원 풀이: 표제는 sati)
- 표제(hw)를 반드시 적는다: **실제로 뜻이 풀이되는 낱말의 기본형**(로마자 빠알리, 구별부호, 소문자)
  - 「X-nti/X-ti …」이면 보통 X(ṃ으로 끝나면 그 꼴을 기본형으로: parittaṃ → paritta).
  - **어원 풀이**(「Vadanti etenāti vādo」「Lubbhanti tena … lobho」「Dukkhatīti dukkhaṃ」): 앞의 동사가 아니라 **끝에서 정의되는 명사**(vāda, lobha, dukkha).
  - 「…nti」가 낱말 자체의 끝인 명사(nikanti, khanti, santi)는 ti를 떼지 않는다.
  - 굵은 글씨가 구절의 일부만이면 풀이되는 말 전체로.

## N (뺌) — 아래는 모두 N
1. 풀이가 아님: 이야기·서술(「…nisīdiṃsu」「kathesi」), 설법 배경(「imaṃ dhammadesanaṃ satthā … ārabbha kathesi」「kā uppatti」), 질문·문답(「katamaṃ …?」「kasmā āha?」), 감탄.
2. 인용: 게송·경문·남의 말의 인용, 「…ti āha / vuttaṃ / pucchi / vadati」로 인용을 이끄는 것, 인용 뒤 풀이 없이 서술이 이어짐.
3. **문법·읽는 법·문헌 설명**: 격·어미·불변사 설명(「upayogatthe sāmivacanaṃ」처럼 낱말 뜻이 아닌 문법 기능만), 이독(「…ti vā pāṭho」만 있고 뜻이 없음), 「etthāpi eseva nayo」「vuttanayameva」처럼 앞을 가리키기만 함, 「ādi」 열거, 장·품 끝 표시(「…vaṇṇanā niṭṭhitā」), 목록 끝맺음.
4. 시학·운율·수사 설명(Subodhālaṅkāra 등에서 시의 예문·장식법 이름·예시 게송 조각) — 낱말 뜻 풀이가 아니면 N.
5. 성전 본문(율장·논장 경문·게송) 자체가 굵은 글씨인 것, 제목·번호·장 이름.
6. 구절이 끊겨 무엇을 풀이하는지 알 수 없음, 또는 풀이가 표제가 아닌 다른 말을 설명함.
7. 확실하지 않으면 N.

## 출력
/home/claude/b26/out/cNN.jsonl, 줄마다 {"id":숫자,"v":"Y"|"N","hw":"Y일 때 표제(기본형)","r":"짧은 이유(한국어)"}
모든 id에 정확히 한 줄씩, 입력 순서대로. **줄마다 직접 읽고 판단**하라(기본값을 정해 두고 예외만 고르는 방식 금지, 코드로 판정 금지). Read로 150줄씩 나눠 읽고 판정한 만큼 heredoc으로 이어 쓴다. 다른 파일은 건드리지 말 것.
끝나면 「cNN 완료: Y ○ / N ○」 한 줄만 보고.
