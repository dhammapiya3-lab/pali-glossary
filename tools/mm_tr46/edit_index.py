import re,json,sys
P=sys.argv[1]; h=open(P,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
i=h.index('const NM=');NM,_=json.JSONDecoder().raw_decode(h[i+9:])
# -vaṃsa → -왕사 (지침)
n=h.count('왐사'); print('왐사 고침',n); h=h.replace('왐사','왕사')
NM['094'][1]=NM['094'][1].replace('왐사','왕사')
F2NM={'01_vinaya_01':'001','01_vinaya_02':'002','01_vinaya_03':'003','01_vinaya_04':'004','01_vinaya_05':'005',
 '02_digha_01':'028','02_digha_02':'029','02_digha_03':'030','03_majjhima_01':'039','03_majjhima_02':'040','03_majjhima_03':'041',
 '04_sanyutta_01':'049','04_sanyutta_02':'050','04_sanyutta_03':'051','04_sanyutta_04':'052','04_sanyutta_05':'053'}
for n in range(1,12): F2NM[f'05_anguttara_{n:02d}']=f'{63+n:03d}'
for f,n in (('01','083'),('02','084'),('03','085'),('04','086'),('05','087'),('06','088'),('07','089'),('08','090'),('09','091'),('10','092'),('11','093'),('12','094'),('13','095'),('18','100'),('19','101')): F2NM['06_khuddaka_'+f]=n
F2NM.update({'07_abhidhamma_01':'134','07_abhidhamma_02':'135','07_abhidhamma_03':'137','07_abhidhamma_05':'138'})
assert len(F2NM)==46
T21={'01_vinaya_03','01_vinaya_05','02_digha_01','02_digha_02','02_digha_03','03_majjhima_01','03_majjhima_02','03_majjhima_03','04_sanyutta_01','05_anguttara_06','05_anguttara_07','06_khuddaka_01','06_khuddaka_03','06_khuddaka_04','06_khuddaka_07','06_khuddaka_10','06_khuddaka_11','06_khuddaka_12','06_khuddaka_13','06_khuddaka_18','07_abhidhamma_03'}
idx=json.load(open('/home/claude/src/T/data/mm_split/index.json')); f2pb={v['mm']:k for k,v in idx.items()}
TRB2={};PBN2={};TRC={}
for f,n in F2NM.items():
    g,nm=NM[n]; nm=nm.replace('쿳다까 니까야 · ','')
    TRB2[f]=[g,f'{nm} · 미얀마어 번역 (종교부)',n+'m']
    PBN2[f2pb[f]]=f'{g} {nm.replace(" 성전","")} 빠알리'
    TRC[f]='eb387ca 앞 판(2026-11-01에 지운 파일)' if f in T21 else 'abed0b1'
js=('\n// 성전 미얀마어 번역 46권 (2026-12-15 더함): 원 저장소 sayadawtejinda/tipitaka 글 바탕, 위방가 465 끝~546은 pndaza 앱 글로 보충, 53곳은 다른 판 글로 고침\n'
    'Object.assign(TRB,'+json.dumps(TRB2,ensure_ascii=False)+');\n'
    'const TRC='+json.dumps(TRC,ensure_ascii=False)+';\n')
rep("const trV=k=>((k.match(/^sayadawtejinda\\/tipitaka (08_\\w+)$/)||[])[1]);",
    js+"const trV=k=>((k.match(/^sayadawtejinda\\/tipitaka (0[1-8]_\\w+)$/)||[])[1]);")
a=h.index('const PBN={'); b=h.index('};',a)+2
h=h[:b]+'\nObject.assign(PBN,'+json.dumps(PBN2,ensure_ascii=False)+');'+h[b:]
# 출처 복사
rep("커밋 ${/^08_visuddhimagga/.test(trV(u[1]))?'022dede':'32f8c31'}",
    "커밋 ${TRC[trV(u[1])]||(/^08_visuddhimagga/.test(trV(u[1]))?'022dede':'32f8c31')}")
rep(", 문단 ${u[2]} (입력본 — 인용은 인쇄본에서 확인)`;return `닛사야 다른 판",
    ", 문단 ${u[2]}${u[4]?' — '+u[4]+(/pndaza/.test(u[4])?' (https://github.com/pndaza/tipitaka_myanmar_cross_plaform, 커밋 6d3cda4)':'')+(/위키문헌/.test(u[4])?' (미얀마어 위키문헌 덤프 2026-12-01)':''):''}${TRC[trV(u[1])]?', 번역·발행: 미얀마 종교부(위키문헌 머리글 기준)':''} (입력본 — 인용은 인쇄본에서 확인)`;return `닛사야 다른 판")
# 카드: 고친 곳·보충 표시
rep("'번역본(닛사야 아님) · 입력본':'입력본 · 위치 찾기용'}</span>",
    "'번역본(닛사야 아님) · 입력본':'입력본 · 위치 찾기용'}</span>${isTr(u[1])&&u[4]?' <span class=\"warn\" title=\"원 저장소 글에 없거나 틀린 곳을 같은 번역의 다른 판 글로 채운 문단입니다\">'+esc(u[4])+'</span>':''}")
# 결과를 닛사야 / 번역본으로 나눔
rep('<section id="res" aria-live="polite"></section>\n<button id="more" type="button" hidden>더 찾기</button>',
'''<style>
.kinds{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:4px 0 10px;font-size:14px;color:var(--mut)}
.kinds button[aria-pressed=true]{background:var(--acc);color:var(--bg);border-color:var(--acc);font-weight:700}
.kh{font-size:19px;margin:18px 0 2px;padding-top:8px;border-top:3px solid var(--acc);display:flex;flex-wrap:wrap;gap:4px 10px;align-items:baseline}
.kh small{font-weight:400;font-size:13.5px;color:var(--mut)}
.kst{font-weight:400;font-size:14px;color:var(--mut)}
</style>
<div class="kinds" role="group" aria-label="결과 보기">결과 보기:
<button type="button" data-kind="all" aria-pressed="true">둘 다 (나눠서)</button>
<button type="button" data-kind="n" aria-pressed="false">닛사야만</button>
<button type="button" data-kind="t" aria-pressed="false">번역본만 (닛사야 아님)</button>
</div>
<div id="res">
<section id="secN" hidden><h2 class="kh">닛사야 <small>빠알리 낱말과 미얀마어 풀이의 짝 — 입력본·기계 판독·위키문헌 입력본</small> <span class="kst" id="stN" aria-live="polite"></span></h2><div id="resN"></div><button id="moreN" type="button" hidden>닛사야 더 찾기</button></section>
<section id="secT" hidden><h2 class="kh">번역본 (닛사야 아님) <small>미얀마어로 옮긴 글 — 성전 46권(종교부)·청정도론(마하시 사야도)·법구경 주석서·자따까</small> <span class="kst" id="stT" aria-live="polite"></span></h2><div id="resT"></div><button id="moreT" type="button" hidden>번역본 더 찾기</button></section>
</div>''')
# search(): 종류(n/t)로 조각을 가름
rep("async function search(words,book){\n  let ks=null;for(const w of words){const s=await shardSet(w);ks=ks?new Set([...ks].filter(x=>s.has(x))):s}\n  const list=[...ks].sort((a,b)=>a-b);",
    "async function search(words,book,kind){\n  let ks=null;for(const w of words){const s=await shardSet(w);ks=ks?new Set([...ks].filter(x=>s.has(x))):s}\n  const TS=new Set(C.meta.trShards||[]);\n  const list=[...ks].filter(k=>kind==='t'?TS.has(k):!TS.has(k)).sort((a,b)=>a-b);")
rep("if((!book||S[ui][1]===book)&&res.every(r=>r.test(F[ui])))out.push(S[ui]);",
    "if((!book||S[ui][1]===book)&&(kind==='t')===isTr(S[ui][1])&&res.every(r=>r.test(F[ui])))out.push(S[ui]);")
# more/run 바꾸기
a=h.index('let SR=null,WORDS=[],gen=0;'); b=h.index('function card(u){')
h=h[:a]+"let SR={n:null,t:null},WORDS=[],gen=0,KIND='all';const SHOWN=[],CNT={n:0,t:0};\n"+h[b:]
a=h.index('async function more(){'); b=h.index("$('#go').addEventListener('click',run);")
h=h[:a]+'''const KN={n:'닛사야',t:'번역본'};
async function more(kd){
  const g=gen,sfx=kd.toUpperCase();$('#more'+sfx).hidden=true;$('#st'+sfx).textContent='찾는 중…';
  const r=await SR[kd].next(30);if(g!==gen)return;
  $('#res'+sfx).insertAdjacentHTML('beforeend',r.hits.map(card).join(''));
  CNT[kd]+=r.hits.length;const n=CNT[kd];
  $('#st'+sfx).textContent=n?`${n.toLocaleString('ko-KR')}개 보임${r.done?' — 모두 찾음':''}`:(r.done?'— 찾은 결과 없음':'');
  $('#more'+sfx).hidden=r.done;
  return n;
}
function showKinds(){for(const kd of ['n','t'])$('#sec'+kd.toUpperCase()).hidden=!(SR[kd]&&(KIND==='all'||KIND===kd))}
async function run(){
  const q=$('#q').value.trim();gen++;const g=gen;SHOWN.length=0;CNT.n=CNT.t=0;
  for(const s of ['N','T']){$('#res'+s).innerHTML='';$('#more'+s).hidden=true;$('#st'+s).textContent=''}
  SR={n:null,t:null};showKinds();
  WORDS=qWords(q);if(!WORDS.length){$('#st').textContent='두 글자 이상 넣으세요.';return}
  const bk=$('#bk').value,bt=bk?isTr(bk):null;
  $('#st').textContent='찾는 중…';
  for(const kd of ['n','t']){if(bk&&bt!==(kd==='t'))continue;SR[kd]=await search(WORDS,bk,kd);if(g!==gen)return}
  showKinds();
  const ns=await Promise.all(['n','t'].map(kd=>SR[kd]?more(kd):0));if(g!==gen)return;
  $('#st').textContent=(ns[0]||ns[1])?`닛사야 ${CNT.n.toLocaleString('ko-KR')}개 · 번역본 ${CNT.t.toLocaleString('ko-KR')}개 보임 (아래 두 칸에 나눠 보입니다. 칸마다 「더 찾기」)`:'찾은 결과가 없습니다.';
}
document.querySelector('.kinds').addEventListener('click',e=>{const b=e.target.closest('[data-kind]');if(!b)return;KIND=b.dataset.kind;document.querySelectorAll('.kinds [data-kind]').forEach(x=>x.setAttribute('aria-pressed',x===b?'true':'false'));showKinds()});
'''+h[b:]
rep("$('#more').addEventListener('click',more);","$('#moreN').addEventListener('click',()=>more('n'));\n$('#moreT').addEventListener('click',()=>more('t'));")
# 머리글·설명
rep('닛사야는 아니지만 미얀마어 번역본 — 마하시 사야도의 『청정도론』 번역, 법구경 주석서 번역, 자따까 주석서 번역 — 도 함께 찾을 수 있습니다.',
    '닛사야는 아니지만 미얀마어 번역본 — 빠알리 성전 46권의 미얀마어 번역(미얀마 종교부), 마하시 사야도의 『청정도론』 번역, 법구경 주석서 번역, 자따까 주석서 번역 — 도 함께 찾을 수 있습니다. <b>결과는 「닛사야」와 「번역본(닛사야 아님)」 두 칸으로 나눠 보입니다.</b>')
rep('청정도론·법구경 주석서·자따까의 미얀마어 번역문도 함께 찾을 수 있습니다.">','빠알리 성전 46권(율장·경장·논장)과 청정도론·법구경 주석서·자따까의 미얀마어 번역문도 함께 찾을 수 있고, 결과는 닛사야와 번역본(닛사야 아님) 두 칸으로 나뉩니다.">')
LI='''<li><b>빠알리 성전 46권 미얀마어 번역 — 닛사야 아님 (2026-12-15 더함)</b> — 『ပိဋကတ်တော် မြန်မာပြန်』(율장 5·디가 3·맛지마 3·상윳따 5·앙굿따라 11·쿳다까 15·논장 4권), 125,442문단입니다. 번역·발행은 미얀마 종교부(သာသနာရေးဦးစီးဌာန)로 보입니다(미얀마어 위키문헌 머리글 기준 — 인쇄본 표제지로 확인한 것은 아님, 인쇄 연도·쇄 모름). 같은 번역이 세 곳에 입력되어 있어 책 전체를 낱말 단위로 대조한 뒤, 오자가 가장 적은 <a href="https://github.com/sayadawtejinda/tipitaka" rel="noopener">sayadawtejinda/tipitaka</a> 판(커밋 abed0b1의 <code>data/0[1-7]_*.html</code> 25권 + 2026-11-01 커밋 eb387ca에서 지운 21권은 그 앞 판)을 바탕으로 삼았습니다. 그 판에서 모자란 곳은 같은 번역의 다른 판으로 채웠고, 그 문단에는 따로 표시를 붙였습니다: ① <b>위방가(논장 2권) 465단락 끝 ~ 546단락</b> — 이 판에서 빠지고 그 자리에 뒤쪽 글 33문단이 잘못 들어가 있어, 그 33문단을 빼고 <a href="https://github.com/pndaza/tipitaka_myanmar_cross_plaform" rel="noopener">pndaza/tipitaka_myanmar_cross_plaform</a>(커밋 6d3cda4) 글 916문단으로 채움(「pndaza에서 보충」) ② 각주 번호 뒤 「ရ」를 숫자 「၇」로 잘못 바꾼 19곳은 pndaza 글로(「pndaza 글로 고침」) ③ 미얀마어 위키문헌에서만 고친 34곳(빠찟띠야·앙굿따라 여덟의 모음·붓다왕사)은 위키문헌 글로(「위키문헌 글로 고침」, 덤프 2026-12-01). 그 밖의 글은 고치지 않았습니다. 테라가타·테리가타는 새 맞춤법에 장로마다 사연 줄이 붙은 판입니다. 문단마다 빠알리 책·쪽은 원 저장소의 <code>data/mm_split/</code>에 글을 맞춰 정했고(118,479문단은 글로 찾음, 6,157문단은 앞 문단의 쪽을 따름, 처음 61문단은 쪽 없음, 위방가 보충 문단은 6차 결집본 단락의 첫 쪽), 그 쪽의 닛사야 스캔과 이 사이트의 같은 쪽 닛사야 입력본을 이었습니다. 판 정보와 대조 기록은 공개 저장소 문서와 프로젝트의 「삼장번역_판본정보」에 있습니다.</li>
<li><b>결과를 두 칸으로 나눔 (2026-12-15)</b> — 검색 결과는 「닛사야」 칸(입력본·스캔본 기계 판독·위키문헌 입력본)과 「번역본(닛사야 아님)」 칸으로 나눠 보이고, 칸마다 「더 찾기」가 따로 있습니다. 「결과 보기」 단추로 한 칸만 볼 수도 있습니다.</li>
'''
rep('<li><b>찾는 방법</b>',LI+'<li><b>찾는 방법</b>')
open(P,'w',encoding='utf-8').write(h)
print('ok')
