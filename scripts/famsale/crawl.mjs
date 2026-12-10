// 패밀리세일 모음 — 어미새 새 글 찾기 · 본문 받기 · 열린 세일 주소 살아 있는지 (2026-12-10)
// 4번 규칙: 화면 없는(headless) 브라우저만. 어미새는 curl · HeadlessChrome 이름을 막아서 보통 크롬 이름을 쓰고, 2.5초씩 쉰다.
// 입장코드는 넣어 보지 않는다 — 페이지가 열리는지 · 종료 안내가 뜨는지만 본다.
import { chromium } from 'playwright';
import fs from 'fs';
const F = '/Users/beulaiteubideu/server/famsale';
const W = F + '/work';
fs.mkdirSync(W + '/posts', { recursive: true });
const seen = new Set(JSON.parse(fs.readFileSync(F + '/state/seen.json')));
const sales = JSON.parse(fs.readFileSync(F + '/state/sales.json'));
const TODAY = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
const isOpen = s => !s.ended && !(s.end && s.end < TODAY);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const UA_PC = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36';
const UA_M = 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1';

const b = await chromium.launch({ headless: true });
const p = await b.newPage({ locale: 'ko-KR', userAgent: UA_PC });
await p.route('**/*', r => ['image', 'media', 'font', 'stylesheet'].includes(r.request().resourceType()) || /googlesyndication|doubleclick|adsbygoogle/.test(r.request().url()) ? r.abort() : r.continue());
let blocked = 0;
async function get(u) {
  for (let t = 0; t < 3; t++) {
    try { const r = await p.goto(u, { waitUntil: 'domcontentloaded', timeout: 30000 }); if (r.status() === 200) return await p.content(); console.log('code', r.status(), u); }
    catch (e) { console.log('err', e.message.slice(0, 80)); }
    await sleep(20000 * (t + 1));
  }
  blocked++; return null;
}

// 1) 새 글 찾기
const fresh = [];
for (const mid of ['fs', 'os', 'rt', 'ec'])
  for (const kw of ['패밀리', '입장코드', '임직원', '초대코드', '폐쇄몰', '시크릿세일'])
    for (let pg = 1; pg <= 2; pg++) {
      const h = await get(`https://eomisae.co.kr/index.php?mid=${mid}&search_target=title_content&search_keyword=${encodeURIComponent(kw)}&page=${pg}`);
      if (!h) break;
      let n = 0;
      for (const m of h.matchAll(/"headline":\s*"(.*?)",\s*"url":\s*"(\/[a-z]+\/\d+)"/g)) {
        const url = m[2]; let t = m[1]; try { t = JSON.parse('"' + t + '"'); } catch {}
        if (seen.has(url)) continue;
        seen.add(url);
        if (t === 'list_ad_link') continue;
        fresh.push({ title: t, url, mid, kw: [kw] }); n++;
      }
      await sleep(2500);
      if (n === 0) break;   // 이 쪽에 새 글이 없으면 다음 쪽도 없다(최신순)
    }
console.log('새 글', fresh.length);

// 2) 본문 받기 — 새 글 + 아직 열린 세일 글(댓글로 "막혔다"가 올라왔는지 다시 봄)
const refetch = [...fresh.map(x => x.url), ...sales.filter(isOpen).map(s => s.src)];
for (const u of [...new Set(refetch)]) {
  const id = u.split('/').pop();
  const h = await get('https://eomisae.co.kr' + u);
  if (h) fs.writeFileSync(`${W}/posts/${id}.html`, h);
  await sleep(2500);
}

// 3) 열린 세일 주소 살아 있는지
const ctx = await b.newContext({ locale: 'ko-KR', userAgent: UA_M, viewport: { width: 390, height: 844 } });
const alive = {};
for (const s of sales.filter(isOpen)) {
  if (!s.url) continue;
  const q = await ctx.newPage(); const o = {};
  q.on('dialog', d => { o.dialog = d.message(); d.dismiss().catch(() => {}); });
  try {
    const r = await q.goto(s.url, { waitUntil: 'domcontentloaded', timeout: 25000 }); await q.waitForTimeout(3500);
    const t = (await q.evaluate(() => document.body ? document.body.innerText : '')).replace(/\s+/g, ' ');
    Object.assign(o, { status: r?.status(), final: q.url().slice(0, 150), title: (await q.title()).slice(0, 80), len: t.length,
      hits: (t.match(/.{0,30}(종료|마감|끝났|기간이 아닙|진행하지 않|존재하지 않|입장 ?코드|코드를 입력|품절).{0,30}/g) || []).slice(0, 5) });
  } catch (e) { o.err = e.message.slice(0, 80); }
  alive[s.id] = o; await q.close();
}
await b.close();
fs.writeFileSync(W + '/crawl.json', JSON.stringify({ day: TODAY, fresh, refetched: [...new Set(refetch)], alive, blocked }, null, 1));
fs.writeFileSync(W + '/seen_next.json', JSON.stringify([...seen].sort()));   // 다 끝난 뒤에만 run.py 가 state 로 옮김
console.log('끝 · 막힘', blocked);
