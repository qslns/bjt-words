// 12/10 시험: 분카 칸(홈 맨 위 · 'BK:' 장 1–50 … · '분카 S' 배지 · 다른 칸 장 키 그대로 · 새 카드 열기)
// 쓰기: BKD=bk_data.json [KEY=JPT 열쇠 파일] [OLD=배포 중인 index.html] node test_1210.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const BASE = process.env.BASE || 'http://127.0.0.1:8765/';
const data = JSON.parse(fs.readFileSync(process.env.DATA || '/home/claude/work/build/data_app.json', 'utf8'));
const BKD = JSON.parse(fs.readFileSync(process.env.BKD, 'utf8'));
const KEY = process.env.KEY ? fs.readFileSync(process.env.KEY, 'utf8').trim() : '';
const OLD = process.env.OLD || '/home/claude/bjt-words/index.html';
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log('  ok  ', m); } else { fail++; console.log('  FAIL', m); } };
const byId = new Map(data.words.map(w => [w.id, w])); BKD.cards.forEach(c => byId.set(c.id, c));
const N = BKD.order.length, NEWN = BKD.cards.length;
const browser = await chromium.launch({ ...(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {}) });
async function newCtx(vp, key) { const ctx = await browser.newContext({ viewport: vp || { width: 820, height: 1180 }, serviceWorkers: 'block' }); if (key) await ctx.addInitScript(k => { try { localStorage.setItem('bjt500.jxkey.v1', k); } catch (e) {} }, key); return ctx; }
async function openPage(ctx, url, html) {
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  if (html) await page.route(u => { const p = new URL(u).pathname; return p === '/' || p === '/index.html'; }, r => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }));
  await page.goto(url); await page.waitForSelector('#v-home .book', { state: 'attached' });
  return { page, errs };
}
const openFold = async (page, key) => { await page.evaluate(k => { const d = document.querySelector('#v-home details.gf[data-g="' + k + '"]'); if (d) d.open = true; }, key); await page.waitForTimeout(50); };
const keysOf = page => page.evaluate(() => ({ non: window.__t.CHAPTERS.filter(c => !c.bk).map(c => c.i + '|' + c.key), kz: window.__t.KZCH.map(c => c.key), kzo: window.__t.KZO.join(''), jx: window.__t.JX.state, xn: window.__t.XORDER.length }));

// ---------- 0. 배포 중인 앱의 장 키(열쇠 없음 · 열쇠 있음) ----------
const old = {};
for (const k of ['', KEY].filter((x, i) => i === 0 || x)) {
  const ctx = await newCtx(null, k); const { page } = await openPage(ctx, BASE, fs.readFileSync(OLD, 'utf8'));
  old[k ? 'key' : 'nokey'] = await keysOf(page); await ctx.close();
}

// ---------- 1. 열쇠 없이: 분카 칸이 맨 위, 다른 칸 그대로 ----------
for (const k of ['', KEY].filter((x, i) => i === 0 || x)) {
  const tag = k ? '(JPT 열쇠 있음)' : '(JPT 열쇠 없음)';
  const ctx = await newCtx(null, k); const { page, errs } = await openPage(ctx, BASE);
  const st = await page.evaluate(() => ({ n: window.__t.KORDER.length, add: window.__t.BK.add, order: window.__t.KORDER.join(), chs: window.__t.CHAPTERS.filter(c => c.bk).map(c => ({ i: c.i, r: c.a + '-' + c.b + ':' + c.kind, k: c.key, cnt: c.cnt })), last: window.__t.CHAPTERS.length }));
  ok(st.n === N && st.add === NEWN && st.order === BKD.order.join(), tag + ' 분카 ' + st.n + '개(새 카드 ' + st.add + ') · 순서 = 묶음 순서');
  const want = []; for (let e = Math.min(N, 50); ; e = Math.min(N, e + 50)) { want.push('1-' + e + ':step'); if (e >= N) break; }
  ok(st.chs.map(c => c.r).join() === want.join(), tag + ' 장 ' + st.chs.length + '개: ' + st.chs.map(c => c.r.split(':')[0]).join(' '));
  ok(st.chs.every(c => /^BK:/.test(c.k)) && new Set(st.chs.map(c => c.k)).size === st.chs.length && st.chs[st.chs.length - 1].i === st.last - 1, tag + ' 분카 장 키는 BK:로 시작 · 서로 다름 · CHAPTERS 맨 뒤');
  const kk = await keysOf(page), o = old[k ? 'key' : 'nokey'];
  ok(kk.jx === o.jx && kk.xn === o.xn, tag + ' JPT 창 상태 그대로: ' + kk.jx + ' ' + kk.xn);
  ok(JSON.stringify(kk.non) === JSON.stringify(o.non), tag + ' 기본·BJT·N3·N2·JPT 장 ' + kk.non.length + '개: 번호·키 전부 그대로');
  ok(JSON.stringify(kk.kz) === JSON.stringify(o.kz) && kk.kzo === o.kzo, tag + ' 한자 칸 순서·장 키 그대로');
  const folds = await page.$$eval('#v-home .wrap.home > section.grp > details.gf', a => a.map(d => d.dataset.g));
  ok(folds[0] === 'BK', tag + ' 홈 맨 위 = 분카 (' + folds.join(' ') + ')');
  const head = await page.textContent('#v-home details.gf[data-g="BK"] > summary'); ok(/분카 단어/.test(head) && head.includes('분카 1–' + N), tag + ' 분카 머리: ' + head.replace(/\s+/g, ' ').slice(0, 40));
  const ver = await page.textContent('#v-home .ver'); ok(ver.includes('분카 ' + N + '개'), tag + ' 아래 줄: ' + ver.trim().slice(-30));
  ok(errs.length === 0, tag + ' no errors ' + errs.slice(0, 2).join(' | '));
  await ctx.close();
}

// ---------- 2. 장 열기 · 배지 · 번호 · 새 카드 해설 ----------
{
  const ctx = await newCtx(null, KEY); const { page, errs } = await openPage(ctx, BASE);
  const chs = await page.evaluate(() => window.__t.CHAPTERS.filter(c => c.bk).map(c => ({ i: c.i, name: document.querySelector('#v-home .book[data-i="' + c.i + '"] .b-ch') ? document.querySelector('#v-home .book[data-i="' + c.i + '"] .b-ch').textContent : '' })));
  ok(chs.every((c, n) => c.name === '분카·' + (n + 1) + '章'), '장 이름 분카·1章 …: ' + chs.map(c => c.name).join(' '));
  await openFold(page, 'BK');
  await page.click('#v-home .book[data-i="' + chs[chs.length - 1].i + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  const title = await page.textContent('#v-study .sbar .sb-t'); ok(title.includes('분카·' + chs.length + '章') && title.includes('분카 1–' + N), '공부 화면 제목: ' + title.replace(/\s+/g, ' ').slice(0, 40));
  const seen = []; let newSeen = 0, exOk = true, scOk = true;
  for (let n = 0; n < 40; n++) {
    const id = await page.evaluate(() => window.__t.ui.id); const w = byId.get(id), jn = BKD.order.indexOf(id) + 1;
    const tags = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => ({ t: x.textContent, c: x.className })));
    const no = await page.textContent('#v-study .cf-top .no');
    const bt = tags[0];
    const good = jn > 0 && bt && bt.t === '분카 S' && /\bt-S\b/.test(bt.c) && no.includes('분카 ' + jn);
    const others = (w.bn != null ? tags.some(x => x.t === '기본') : !tags.some(x => x.t === '기본')) && (w.ord != null ? tags.some(x => /^BJT/.test(x.t)) : !tags.some(x => /^BJT/.test(x.t)));
    seen.push({ id, w: w.w, tags: tags.map(x => x.t).join('|'), good: !!good, others });
    if (id >= 40000 && newSeen < 5) {
      newSeen++;
      await page.click('#v-study [data-act="explain"] >> visible=true'); await page.waitForTimeout(350);
      const ex = await page.evaluate(() => { const e = document.querySelector('#v-study .ex'); return e ? { sents: e.querySelectorAll('.sent').length, scene: [...e.querySelectorAll('.scene')].map(x => x.textContent.replace(/\s+/g, ' ').trim()), html: e.innerHTML } : null; });
      if (!ex || ex.sents < 2 || /undefined|NaN/.test(ex.html)) exOk = false;
      if (ex && !ex.scene.every(t => /^(학교|생활|패션|독해)/.test(t))) scOk = false;
    }
    await page.click('#v-study [data-act="' + (n % 7 === 3 ? 'ng' : 'ok') + '"] >> visible=true'); await page.waitForTimeout(n % 7 === 3 ? 500 : 380);
    if (n % 7 === 3) { const nx = await page.$('#v-study [data-act="next"] >> visible=true'); if (nx) { await nx.click(); await page.waitForTimeout(380); } }
    const done = await page.evaluate(() => !window.__t.getRun() || window.__t.getRun().ph === 'loop'); if (done) break;
  }
  ok(seen.length >= 20 && seen.every(s => s.good), '분카 장 카드 배지 맨 앞 "분카 S" + 번호(분카 n): ' + seen.slice(0, 5).map(s => s.w + '[' + s.tags + ']').join(' '));
  ok(seen.every(s => s.others), '기본·BJT 배지도 그대로 같이 붙음: ' + seen.filter(s => s.tags.split('|').length > 1).slice(0, 4).map(s => s.w + '[' + s.tags + ']').join(' '));
  ok(NEWN === 0 || (newSeen > 0 && exOk && scOk), '새 카드 ' + newSeen + '장: 해설 · 예문 2개 · 장면(학교/생활/패션/독해) 표시');
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(200);
  const prog = await page.evaluate(i => { const c = window.__t.H.ch[i]; return c ? { cur: !!c.cur, k: c.k } : null; }, chs[chs.length - 1].i);
  ok(prog && prog.cur && /^BK:/.test(prog.k), '분카 장 진행 상태 저장됨');
  // 다시 열어도 진행 그대로
  await page.reload(); await page.waitForSelector('#v-home .book', { state: 'attached' });
  const prog2 = await page.evaluate(i => { const c = window.__t.H.ch[i]; return c ? { cur: !!c.cur, k: c.k } : null; }, chs[chs.length - 1].i);
  ok(prog2 && prog2.cur && prog2.k === prog.k, '새로 고침 뒤에도 분카 장 진행 그대로');
  const res = await page.textContent('#v-home .resume').catch(() => ''); ok(/분카/.test(res), '이어서 하기 = 분카 장: ' + String(res).replace(/\s+/g, ' ').slice(0, 30));
  // 장 단어 목록 번호
  await page.evaluate(i => { const b = document.createElement('button'); b.dataset.act = 'chList'; b.dataset.i = i; document.body.appendChild(b); b.click(); b.remove(); }, chs[chs.length - 1].i);
  await page.waitForTimeout(300);
  const nums = await page.$$eval('#slist .row .num', a => a.map(x => x.textContent));
  ok(nums.length === N && nums.every((t, i) => t === '분' + (i + 1)), '장 목록 번호 분1 … 분' + N);
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  // 전체 목록: 분카 거르기
  await page.evaluate(() => { const b = document.createElement('button'); b.dataset.act = 'browse'; document.body.appendChild(b); b.click(); b.remove(); });
  await page.waitForTimeout(250);
  await page.click('[data-act="bf"][data-grp="tier"][data-v="BK"]'); await page.waitForTimeout(300);
  const meta = await page.textContent('#bmeta'); ok(meta.replace(/,/g, '').includes(String(N)), '목록 분카 거르기: ' + meta.slice(0, 20));
  // 도움말
  const guide = await page.evaluate(() => document.querySelector('#v-home details.guide').textContent); ok(guide.includes('분카 S'), '도움말에 분카 설명');
  ok(errs.length === 0, 'no errors (장 열기) ' + errs.slice(0, 3).join(' | '));
  await ctx.close();
}

// ---------- 3. 좁은 화면(390px) ----------
{
  const ctx = await newCtx({ width: 390, height: 844 }, KEY); const { page, errs } = await openPage(ctx, BASE);
  await openFold(page, 'BK');
  const over = await page.evaluate(() => Math.max(document.documentElement.scrollWidth - innerWidth, 0)); ok(over <= 1, '390px 홈 넘침 없음: ' + over);
  ok(errs.length === 0, 'no errors (390px)');
  await ctx.close();
}
console.log(`\n${pass} passed, ${fail} failed`);
await browser.close();
process.exit(fail ? 1 : 0);
