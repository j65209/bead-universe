import { chromium } from 'playwright';
const U={
concept1:'https://www.concepts1one.co.kr/shop/big_section.php?cno1=1776',
tefal:'https://m.tefalworld.com/product/list.html?cate_no=160&page=1',
nomanual:'https://kream.co.kr/content/21447',
giordano:'https://m.giordano.co.kr/shop/big_section.php?cno1=3407',
ys:'https://www.ys-sports.com/',
atopalm:'https://neopharmshop.co.kr/event/fs.html?evtno=fs202612',
khakis:'https://family-sale.khakis2020.com/',
haatz:'https://m.haatzmall.com/board/view.php?bdId=event&sno=213',
gurm:'https://gurm.kr/familysale26.html',
clio:'https://m.brand.naver.com/clio/products/13063297594',
tonymoly:'https://tonymoly.com/s/jh5',
alzip:'https://m.alzipmat.com/product/project_familysale.html',
sweetch:'https://sweetch.co.kr/product/list.html?cate_no=354',
outofall:'https://outofall.co.kr/wz/secret.html',
starlux:'https://www.561.co.kr/family/cert',
geox:'https://kumhwabr.cafe24.com/shop6/product/list.html?cate_no=628',
gbh:'https://gbh.kr/2026FAMILYSALE',
sculp:'https://sculpstore.com/outlet/list.html?cate_no=3205',
codegraphy:'https://code-graphy.com/secret',
denby:'https://denbykr.cafe24.com/product/project.html?cate_no=428',
scrub:'https://scrubdaddy.kr/family_sale.html',
yeseyesee:'https://kream.co.kr/content/18424',
puma:'https://em.puma.co.kr/',
otoki:'https://www.otokimall.com/',
levis:'https://m.lfmall.co.kr/app/event/115517',
};
const b=await chromium.launch({headless:true});
const ctx=await b.newContext({locale:'ko-KR',userAgent:'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1',viewport:{width:390,height:844}});
const out={};
for (const [k,u] of Object.entries(U)){
  const p=await ctx.newPage(); p.on('dialog',d=>{out[k]={...(out[k]||{}),dialog:d.message()};d.dismiss().catch(()=>{})});
  try{ const r=await p.goto(u,{waitUntil:'domcontentloaded',timeout:25000}); await p.waitForTimeout(3500);
    const t=(await p.evaluate(()=>document.body?document.body.innerText:'')).replace(/\s+/g,' ');
    const og=await p.evaluate(()=>document.querySelector('meta[property="og:image"]')?.content||'');
    const hits=(t.match(/.{0,30}(종료|마감|끝났|기간이 아닙|진행하지 않|존재하지 않|입장 ?코드|코드를 입력|비밀번호|인증|품절).{0,30}/g)||[]).slice(0,5);
    out[k]={...(out[k]||{}),status:r?.status(),final:p.url().slice(0,120),title:(await p.title()).slice(0,60),len:t.length,og,hits};
  }catch(e){ out[k]={err:e.message.slice(0,80)}; }
  console.log(k,JSON.stringify(out[k]));
  await p.close();
}
await b.close();
