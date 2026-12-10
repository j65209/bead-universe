import { chromium } from 'playwright';
import fs from 'fs';
const E='./famsale-work';
const D=E+'/posts'; fs.mkdirSync(D,{recursive:true});
const b = await chromium.launch({ headless: true });
const p = await b.newPage({ locale:'ko-KR', userAgent:'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36' });
await p.route('**/*', r => ['image','media','font','stylesheet'].includes(r.request().resourceType()) || /googlesyndication|doubleclick|adsbygoogle/.test(r.request().url()) ? r.abort() : r.continue());
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function get(u){ for(let t=0;t<3;t++){ try{ const r=await p.goto(u,{waitUntil:'domcontentloaded',timeout:30000}); if(r.status()===200) return await p.content(); console.log('code',r.status(),u);}catch(e){console.log('err',e.message.slice(0,80));} await sleep(20000*(t+1)); } return null; }
const R=JSON.parse(fs.readFileSync(E+'/raw/recent.json')); const have=new Set(R.map(x=>x.url));
for (const mid of ['fs','os','rt']) for (const kw of ['폐쇄몰','시크릿세일','임직원몰','패밀리데이']) for (let pg=1; pg<=2; pg++){
  const h=await get(`https://eomisae.co.kr/index.php?mid=${mid}&search_target=title_content&search_keyword=${encodeURIComponent(kw)}&page=${pg}`);
  if(!h) break; let n=0;
  for (const m of h.matchAll(/"headline":\s*"(.*?)",\s*"url":\s*"(\/[a-z]+\/\d+)"/g)){ const url=m[2]; let t=m[1]; try{t=JSON.parse('"'+t+'"')}catch{}
    if(t!=='list_ad_link' && +url.split('/').pop()>=205000000 && !have.has(url)){ have.add(url); R.push({title:t,url,mid,kw:[kw]}); n++; } }
  console.log('list',mid,kw,pg,'new',n,'total',R.length); await sleep(2500); if(n===0) break;
}
fs.writeFileSync(E+'/raw/recent.json',JSON.stringify(R,null,1));
let i=0; for (const it of R){ const id=it.url.split('/').pop(); const fn=`${D}/${id}.html`;
  if(fs.existsSync(fn)&&fs.statSync(fn).size>5000) continue;
  const h=await get('https://eomisae.co.kr'+it.url); if(h){fs.writeFileSync(fn,h); i++; console.log('post',i,id);} await sleep(2500); }
console.log('DONE posts',i,'total',R.length);
await b.close();
