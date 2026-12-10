import json, sys, datetime, html
SRC, OUT = sys.argv[1], sys.argv[2]
d = json.load(sys.stdin if SRC == '-' else open(SRC))
now = datetime.datetime.now().strftime('%m월 %d일 %H:%M')
data = json.dumps(d, ensure_ascii=False).replace('</', '<\\/')
page = r'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="robots" content="noindex,nofollow">
<meta name="referrer" content="no-referrer">
<title>패밀리세일 모음 · 입장코드</title>
<meta property="og:title" content="패밀리세일 모음 · 입장코드">
<meta property="og:description" content="지금 열려 있는 패밀리세일 · 입장코드 · 주력 상품 한눈에">
<meta property="og:image" content="https://beaduniverse.kr/og-symbol.png">
<meta property="og:url" content="https://beaduniverse.kr/famsale/">
<style>
:root{--bg:#f5f4f0;--card:#fff;--ink:#141414;--mute:#6b6b6b;--line:#e6e4de;--live:#0a7d4f;--liveb:#e3f4ec;--warn:#b25d00;--warnb:#fdf0dc;--dead:#a32020;--deadb:#fbe6e6;--acc:#141414}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo",Pretendard,"Noto Sans KR",sans-serif;background:var(--bg);color:var(--ink);line-height:1.45}
header{padding:28px 18px 6px;max-width:1080px;margin:0 auto}
h1{margin:0;font-size:22px;letter-spacing:-.02em}
.sub{margin:6px 0 0;color:var(--mute);font-size:13px}
.stats{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0 4px}
.stat{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:9px 13px;font-size:12px;color:var(--mute)}
.stat b{display:block;font-size:19px;color:var(--ink);font-variant-numeric:tabular-nums}
.tools{position:sticky;top:0;z-index:5;background:rgba(245,244,240,.94);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.tools .in{max-width:1080px;margin:0 auto;padding:10px 18px;display:flex;flex-direction:column;gap:8px}
.q{width:100%;border:1px solid var(--line);background:#fff;border-radius:10px;padding:10px 12px;font-size:15px}
.chips{display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}.chips::-webkit-scrollbar{display:none}
.chip{flex:none;border:1px solid var(--line);background:#fff;border-radius:999px;padding:6px 12px;font-size:13px;cursor:pointer;white-space:nowrap}
.chip.on{background:var(--acc);border-color:var(--acc);color:#fff}
main{max-width:1080px;margin:0 auto;padding:14px 14px 60px;display:grid;grid-template-columns:1fr;gap:12px}
@media(min-width:720px){main{grid-template-columns:1fr 1fr}}
@media(min-width:1040px){main{grid-template-columns:1fr 1fr 1fr}}
.c{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
.c.ended{opacity:.55}
.th{position:relative;aspect-ratio:2/1;background:#eceae4 center top/cover no-repeat}
.th .st{position:absolute;top:10px;left:10px;font-size:11.5px;font-weight:700;padding:3px 9px;border-radius:999px;background:#fff}
.st.live{color:var(--live)}.st.soon{color:#2457c5}.st.ended{color:var(--mute)}.st.unk{color:var(--mute)}
.bd{padding:13px 14px 14px;display:flex;flex-direction:column;gap:8px;flex:1}
.br{font-size:17px;font-weight:700;letter-spacing:-.01em}
.who{font-size:12px;color:var(--mute);margin-top:-6px}
.meta{font-size:13px;color:#333;display:flex;flex-direction:column;gap:3px}
.meta span{color:var(--mute);display:inline-block;width:38px}
.tags{display:flex;flex-wrap:wrap;gap:5px}
.tag{font-size:12px;background:#f1efe9;border-radius:6px;padding:3px 7px}
.tag.main{background:#141414;color:#fff}
.hl{font-size:13px;color:#333;background:#faf9f6;border-radius:10px;padding:8px 10px}
.hl li{margin:2px 0}.hl ul{margin:0;padding-left:16px}
.code{border:1.5px dashed #c9c5ba;border-radius:12px;padding:9px 10px;display:flex;align-items:center;gap:8px;flex-wrap:wrap}
.code .k{font-family:ui-monospace,Menlo,monospace;font-size:16px;font-weight:700;letter-spacing:.04em;word-break:break-all}
.code button{margin-left:auto;border:0;background:var(--acc);color:#fff;border-radius:8px;padding:7px 11px;font-size:12.5px;font-weight:600;cursor:pointer}
.cs{font-size:11px;font-weight:700;padding:2px 7px;border-radius:999px}
.cs.ok{background:var(--liveb);color:var(--live)}.cs.warn{background:var(--warnb);color:var(--warn)}.cs.dead{background:var(--deadb);color:var(--dead)}.cs.none{background:#eee;color:#555}.cs.unk{background:#eef2fb;color:#2457c5}
.note{font-size:12px;color:var(--mute)}
.lk{display:flex;gap:8px;margin-top:auto;padding-top:4px}
.lk a{flex:1;text-align:center;text-decoration:none;font-size:13px;font-weight:600;border-radius:10px;padding:9px 0;border:1px solid var(--line);color:var(--ink)}
.lk a.go{background:var(--acc);border-color:var(--acc);color:#fff}
.empty{grid-column:1/-1;text-align:center;color:var(--mute);padding:40px 0}
footer{max-width:1080px;margin:0 auto;padding:0 18px 40px;font-size:11.5px;color:var(--mute)}
.toast{position:fixed;left:50%;bottom:28px;transform:translateX(-50%);background:#141414;color:#fff;padding:9px 15px;border-radius:10px;font-size:13px;opacity:0;transition:.2s;pointer-events:none}
.toast.on{opacity:1}
</style></head><body>
<header>
<h1>🛍️ 패밀리세일 모음</h1>
<p class="sub">입장코드 · 주력 상품 · 기간 한눈에 · __NOW__ 기준</p>
<div class="stats" id="stats"></div>
</header>
<div class="tools"><div class="in">
<input class="q" id="q" placeholder="브랜드 · 상품 검색 (예: 패딩, 니트, 화장품)">
<div class="chips" id="st"></div>
<div class="chips" id="cat"></div>
</div></div>
<main id="g"></main>
<footer>입장코드는 커뮤니티에 올라온 공개 정보를 모은 것입니다. 코드가 막혔거나 세일이 일찍 끝날 수 있어요. 상태 표시는 댓글 · 기간을 보고 정리한 것이라 실제와 다를 수 있습니다.</footer>
<div class="toast" id="t"></div>
<script>
const D=__DATA__;
const TODAY=new Date();TODAY.setHours(0,0,0,0);
function status(s){ if(s.ended) return 'ended';
  const st=s.start?new Date(s.start+'T00:00:00'):null, en=s.end?new Date(s.end+'T23:59:59'):null;
  if(en&&en<TODAY) return 'ended'; if(st&&st>TODAY) return 'soon'; if(st||en) return 'live'; return 'unk'; }
const SL={live:'진행 중',soon:'예정',ended:'끝남',unk:'기간 확인'};
const CL={ok:'코드 살아 있음',warn:'막혔다는 말 있음',dead:'막힘 · 끝남',none:'코드 없이 입장',unk:'확인 안 됨'};
D.forEach(s=>s._st=status(s));
const ORD={live:0,soon:1,unk:2,ended:3};
D.sort((a,b)=>ORD[a._st]-ORD[b._st]||(b.posted||'').localeCompare(a.posted||''));
let fSt='open',fCat='전체',q='';
const cats=['전체',...[...new Set(D.flatMap(s=>s.cats||[]))]];
const stOpts=[['open','지금 갈 수 있는 곳'],['code','입장코드 있는 곳'],['all','전체 (끝난 것 포함)']];
function fmtD(x){if(!x)return'';const d=new Date(x+'T00:00:00');return (d.getMonth()+1)+'/'+d.getDate()+'('+'일월화수목금토'[d.getDay()]+')';}
function esc(x){return String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function chips(el,opts,cur,cb){el.innerHTML=opts.map(([v,l])=>`<button class="chip${v===cur?' on':''}" data-v="${esc(v)}">${esc(l)}</button>`).join('');el.onclick=e=>{const b=e.target.closest('.chip');if(b){cb(b.dataset.v);}}}
function render(){
  chips(document.getElementById('st'),stOpts,fSt,v=>{fSt=v;render()});
  chips(document.getElementById('cat'),cats.map(c=>[c,c]),fCat,v=>{fCat=v;render()});
  const qq=q.trim().toLowerCase();
  const L=D.filter(s=>{
    if(fSt==='open'&&s._st==='ended')return false;
    if(fSt==='code'&&(s._st==='ended'||!(s.codes||[]).some(c=>['ok','warn','unk'].includes(c.state))))return false;
    if(fCat!=='전체'&&!(s.cats||[]).includes(fCat))return false;
    if(qq&&!JSON.stringify([s.brand,s.who,s.items,s.main,s.highlights,s.cats]).toLowerCase().includes(qq))return false;
    return true;});
  const open=D.filter(s=>s._st!=='ended');
  document.getElementById('stats').innerHTML=
   `<div class="stat"><b>${open.length}</b>열려 있는 세일</div><div class="stat"><b>${open.filter(s=>(s.codes||[]).some(c=>['ok','warn','unk'].includes(c.state))).length}</b>입장코드 있음</div><div class="stat"><b>${D.length}</b>전체 모음</div>`;
  const g=document.getElementById('g');
  if(!L.length){g.innerHTML='<div class="empty">조건에 맞는 세일이 없어요</div>';return}
  g.innerHTML=L.map((s,i)=>{
    const per=(s.start||s.end)?`${fmtD(s.start)} ~ ${fmtD(s.end)}`:(s.period||'글에서 확인');
    const codes=(s.codes||[]).map(c=>`<div class="code"><div><div class="k">${esc(c.code)}</div><span class="cs ${c.state}">${CL[c.state]||''}</span>${c.note?` <span class="note">${esc(c.note)}</span>`:''}</div>${c.code&&c.state!=='none'&&c.state!=='dead'?`<button data-c="${esc(c.code)}">복사</button>`:''}</div>`).join('');
    return `<article class="c ${s._st==='ended'?'ended':''}">
    <div class="th" style="background-image:url('${esc(s.img||'')}')"><span class="st ${s._st}">${SL[s._st]}</span></div>
    <div class="bd"><div class="br">${esc(s.brand)}</div>${s.who?`<div class="who">${esc(s.who)}</div>`:''}
    <div class="meta"><div><span>기간</span>${esc(per)}</div><div><span>장소</span>${esc(s.where||'온라인')}</div>${s.discount?`<div><span>할인</span>${esc(s.discount)}</div>`:''}</div>
    <div class="tags">${(s.main||[]).map(x=>`<span class="tag main">${esc(x)}</span>`).join('')}${(s.items||[]).map(x=>`<span class="tag">${esc(x)}</span>`).join('')}</div>
    ${(s.highlights||[]).length?`<div class="hl"><ul>${s.highlights.map(h=>`<li>${esc(h)}</li>`).join('')}</ul></div>`:''}
    ${codes}
    ${s.tip?`<div class="note">💡 ${esc(s.tip)}</div>`:''}
    <div class="lk">${s.url?`<a class="go" href="${esc(s.url)}" target="_blank" rel="noopener">세일 들어가기</a>`:''}<a href="https://eomisae.co.kr${esc(s.src)}" target="_blank" rel="noopener">원문 · 댓글</a></div>
    </div></article>`}).join('');
}
document.getElementById('q').oninput=e=>{q=e.target.value;render()};
document.getElementById('g').onclick=e=>{const b=e.target.closest('button[data-c]');if(!b)return;
  navigator.clipboard.writeText(b.dataset.c).then(()=>{const t=document.getElementById('t');t.textContent='입장코드 복사됨: '+b.dataset.c;t.classList.add('on');setTimeout(()=>t.classList.remove('on'),1600)})};
render();
</script></body></html>'''
open(OUT,'w').write(page.replace('__DATA__',data).replace('__NOW__',now))
print('ok',len(d))
