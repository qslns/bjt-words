// 12/1 시험: JPT 창(잠근 묶음 · 열쇠 주소 · 기본 바로 아래 · 'JPT S' 배지 · 하루 분량 장 · 진도 보호)
// 쓰기: PAY=묶음.json KEY=열쇠 파일 WRONG=다른 열쇠 파일 [H250=…/index.html H500=…/index.html] OLD=배포 중인 index.html node test_1201.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const BASE = process.env.BASE || 'http://127.0.0.1:8765/';
const data = JSON.parse(fs.readFileSync(process.env.DATA || '/home/claude/work/build/data_app.json', 'utf8'));
const PAY = JSON.parse(fs.readFileSync(process.env.PAY || '/home/claude/work/jpt/fake/payload_1580.json', 'utf8'));
const KEY = fs.readFileSync(process.env.KEY || '/home/claude/work/jpt/fake/test.key', 'utf8').trim();
const WRONG = fs.readFileSync(process.env.WRONG || '/home/claude/work/jpt/fake/test_wrong.key', 'utf8').trim();
const OLD = process.env.OLD || '/home/claude/bjt-words/index.html';
const H250 = process.env.H250 || '', H500 = process.env.H500 || '';
const BKN = process.env.BKD ? JSON.parse(fs.readFileSync(process.env.BKD, 'utf8')).cards.length : 0;   // 12/10 분카 새 카드 수
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log('  ok  ', m); } else { fail++; console.log('  FAIL', m); } };
const byId = new Map(data.words.map(w => [w.id, w]));
PAY.cards.forEach(c => byId.set(c.id, c));
const N = PAY.order.length, NEWN = PAY.cards.filter(c => PAY.order.includes(c.id)).length;
const CATN = { j1: '한자 1자', j2: '한자 2자', jv: '동사', jc: '복합 동사', ja: '형용사', jd: '부사', jo: '의성어·의태어', jg: '문법 표현', ji: '관용 표현', jp: '속담', kata: '가타카나' };

const browser = await chromium.launch({ ...(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {}) });
async function newCtx(vp) { return browser.newContext({ viewport: vp || { width: 820, height: 1180 }, serviceWorkers: 'block' }); }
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
const keysOf = page => page.evaluate(() => ({ non: window.__t.CHAPTERS.filter(c => !c.jx && !c.bk).map(c => c.i + '|' + c.key), jx: window.__t.CHAPTERS.filter(c => c.jx).map(c => c.key), kz: window.__t.KZCH.map(c => c.key), kzo: window.__t.KZO.join('') }));

// ---------- 0. 배포 중인 앱(JPT 창 없음)의 장 키 ----------
let oldKeys;
{ const ctx = await newCtx(); const { page } = await openPage(ctx, BASE, fs.readFileSync(OLD, 'utf8'));
  oldKeys = await page.evaluate(() => ({ non: window.__t.CHAPTERS.filter(c => !c.bk).map(c => c.i + '|' + c.key), kz: window.__t.KZCH.map(c => c.key), kzo: window.__t.KZO.join('') }));
  await ctx.close(); }

// ---------- 1. 열쇠 없음: 잠긴 한 줄만, 나머지는 예전 그대로 ----------
{
  const ctx = await newCtx(); const { page, errs } = await openPage(ctx, BASE);
  const st = await page.evaluate(() => ({ s: window.__t.JX.state, n: window.__t.XORDER.length, add: window.__t.JX.add, jxch: window.__t.CHAPTERS.filter(c => c.jx).length, parts: [...window.__t.PARTS.keys()].filter(k => /^x/.test(k)).length }));
  ok(st.s === 'locked' && st.n === 0 && st.add === 0 && st.jxch === 0 && st.parts === 0, '열쇠 없음 → 잠김(JPT 단어·장·부 0개)');
  const row = await page.textContent('#v-home .jx-lock'); ok(/JPT 단어/.test(row) && /잠겨 있어요/.test(row), '홈에 잠긴 한 줄: ' + row.slice(0, 30));
  ok((await page.$$('#v-home details.gf[data-g="X"]')).length === 0, '잠겼을 때 JPT 접기 없음');
  const k = await keysOf(page);
  ok(k.non.length === oldKeys.non.length && JSON.stringify(k.non) === JSON.stringify(oldKeys.non), '기본·BJT·N3·N2 장 ' + k.non.length + '개: 번호·키 전부 그대로');
  ok(JSON.stringify(k.kz) === JSON.stringify(oldKeys.kz) && k.kzo === oldKeys.kzo, '한자 칸 순서·장 키 그대로');
  const html = await page.content();
  ok(!html.includes('"id":30000') && !/"jx":1/.test(html), '페이지에 풀린 묶음 없음');
  const ver = await page.textContent('#v-home .ver'); ok(!/JPT/.test(ver), '잠겼을 때 아래 줄에 JPT 없음: ' + ver.trim().slice(0, 50));
  ok(errs.length === 0, 'no errors (잠김) ' + errs.slice(0, 2).join(' | '));
  await ctx.close();
}

// ---------- 2. 틀린 열쇠 ----------
{
  const ctx = await newCtx(); const { page, errs } = await openPage(ctx, BASE + '#jk=' + WRONG);
  const st = await page.evaluate(() => ({ s: window.__t.JX.state, n: window.__t.XORDER.length, hash: location.hash }));
  ok(st.s === 'bad' && st.n === 0 && st.hash === '', '틀린 열쇠 → 안 풀림, 주소에서 열쇠 지워짐');
  const row = await page.textContent('#v-home .jx-lock'); ok(/열쇠가 맞지 않아요/.test(row), '틀린 열쇠 안내: ' + row.slice(0, 30));
  ok(errs.length === 0, 'no errors (틀린 열쇠) ' + errs.slice(0, 2).join(' | '));
  // 같은 브라우저에서 맞는 열쇠 주소를 열면 풀림
  await page.goto(BASE + '#jk=' + KEY); await page.reload(); await page.waitForSelector('#v-home .book', { state: 'attached' });
  ok((await page.evaluate(() => window.__t.JX.state)) === 'open', '맞는 열쇠 주소를 다시 열면 풀림');
  await ctx.close();
}

// ---------- 3. 열쇠 주소로 열기 ----------
{
  const ctx = await newCtx(); const { page, errs } = await openPage(ctx, BASE + '#jk=' + KEY);
  const st = await page.evaluate(k => ({ s: window.__t.JX.state, n: window.__t.XORDER.length, add: window.__t.JX.add, hash: location.hash, href: location.href, stored: localStorage.getItem('bjt500.jxkey.v1') === k, order: window.__t.XORDER.join() }), KEY);
  ok(st.s === 'open' && st.n === N && st.add === NEWN, '열쇠 주소 → 풀림: JPT ' + st.n + '개(새 카드 ' + st.add + ')');
  ok(st.hash === '' && !st.href.includes(KEY) && st.stored, '열쇠는 기기에 저장되고 주소에서는 지워짐');
  ok(st.order === PAY.order.join(), '앱 안 JPT 순서 = 묶음의 순서');
  // 홈: 기본 바로 아래
  const folds = await page.$$eval('#v-home .wrap.home > section.grp > details.gf', a => a.map(d => d.dataset.g));
  const folds2 = folds.filter(g => g !== 'BK');   // 12/10: 맨 위에 분카 칸이 붙음(test_1210.mjs에서 따로 봄)
  ok(folds2.join() === 'B,X,P,L3,L2' || folds2.slice(0, 5).join() === 'B,X,P,L3,L2', '홈 순서: (분카 →) 기본 → JPT → BJT → N3 → N2 (' + folds.join(' ') + ')');
  const head = await page.textContent('#v-home details.gf[data-g="X"] > summary'); ok(/JPT 단어/.test(head) && head.includes('JPT 1–' + N), 'JPT 창 머리: ' + head.replace(/\s+/g, ' ').slice(0, 40));
  // 장 짜임
  const chs = await page.evaluate(() => window.__t.CHAPTERS.filter(c => c.jx).map(c => ({ i: c.i, a: c.a, b: c.b, kind: c.kind, part: c.part, cnt: c.cnt, name: document.querySelector('#v-home .book[data-i="' + c.i + '"] .b-ch') ? document.querySelector('#v-home .book[data-i="' + c.i + '"] .b-ch').textContent : '' })));
  const at = n => chs[n - 1], rg = c => c.a + '-' + c.b + ':' + c.kind;
  if (N === 1580) {
    ok(chs.length === 36, 'JPT 장 36개');
    ok(rg(at(1)) === '1-50:step' && rg(at(5)) === '1-250:step' && rg(at(10)) === '251-500:step' && rg(at(11)) === '1-500:review', '1부: 5章 = 1–250, 10章 = 251–500, 11章 = 1–500 총정리');
    ok(rg(at(16)) === '501-750:step' && rg(at(21)) === '751-1000:step' && rg(at(22)) === '501-1000:review', '2부: 16章 = 501–750, 21章 = 751–1,000, 22章 = 총정리');
    ok(rg(at(23)) === '1001-1050:step' && rg(at(25)) === '1001-1145:step' && rg(at(28)) === '1146-1290:step' && rg(at(31)) === '1291-1435:step' && rg(at(34)) === '1436-1580:step', '3부: 25·28·31·34章 = 145개 묶음 넷');
    ok(rg(at(35)) === '1001-1580:review' && rg(at(36)) === '1-1580:all', '35章 = 1,001–1,580 총정리, 36章 = 전체');
    ok(at(5).cnt === 250 && at(25).cnt === 145 && at(34).cnt === 145 && at(36).cnt === 1580, '장 단어 수 250 · 145 · 1,580');
  }
  ok(chs.every((c, n) => c.name === 'JPT·' + (n + 1) + '章'), '장 이름 JPT·1章 …');
  const k = await keysOf(page);
  ok(JSON.stringify(k.non) === JSON.stringify(oldKeys.non), '풀린 뒤에도 기본·BJT·N3·N2 장 번호·키 그대로(JPT 장은 맨 뒤에 붙음)');
  ok(JSON.stringify(k.kz) === JSON.stringify(oldKeys.kz) && k.kzo === oldKeys.kzo, '풀린 뒤에도 한자 칸 그대로');
  ok(new Set(k.jx).size === k.jx.length && k.jx.every(x => /^X:/.test(x)), 'JPT 장 키는 X:로 시작, 서로 다름');
  const ver = await page.textContent('#v-home .ver'); ok(ver.includes('JPT ' + N.toLocaleString() + '개'), '아래 줄에 JPT 개수: ' + ver.trim().slice(-20));
  const guide = await page.evaluate(() => document.querySelector('#v-home details.guide').textContent); ok(guide.includes('JPT S·A·B·C'), '도움말에 JPT 등급 설명');

  // 장 열기 · 배지
  await openFold(page, 'X'); await openFold(page, 'x0');
  await page.click('#v-home .book[data-i="' + chs[0].i + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  const title = await page.textContent('#v-study .sbar .sb-t'); ok(title.includes('JPT·1章') && title.includes('JPT 1–50'), '공부 화면 제목: ' + title.replace(/\s+/g, ' ').slice(0, 30));
  const seen = []; let newSeen = 0, exOk = true, catOk = true, scOk = true;
  for (let n = 0; n < 34; n++) {
    const id = await page.evaluate(() => window.__t.ui.id); const w = byId.get(id), g = PAY.g[id], jn = PAY.order.indexOf(id) + 1;
    const tags = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => ({ t: x.textContent, c: x.className, ti: x.title })));
    const no = await page.textContent('#v-study .cf-top .no');
    const jt = tags.find(x => /^JPT/.test(x.t));
    const good = jt && jt.t === 'JPT ' + g && /\bt-X\b/.test(jt.c) && (g === 'S') === /\bt-S\b/.test(jt.c) && jt.ti.includes(g + '급') && no.includes('JPT ' + jn);
    const others = (w.bn != null ? tags.some(x => x.t === '기본') : !tags.some(x => x.t === '기본')) && (w.ord != null ? tags.some(x => x.t === 'BJT ' + w.t) : !tags.some(x => /^BJT/.test(x.t))) && (w.jl ? tags.some(x => x.t === 'N' + w.jl + ' ' + w.jg) : !tags.some(x => /^N\d/.test(x.t)));
    seen.push({ id, w: w.w, tags: tags.map(x => x.t).join('|'), good: !!good, others });
    if (id >= 30000) {
      newSeen++;
      const cat = await page.$$eval('#v-study .cf-top > span', a => a.map(x => x.textContent));
      if (!cat.includes(CATN[w.c])) catOk = false;
      if (newSeen <= 4) {
        await page.click('#v-study [data-act="explain"] >> visible=true'); await page.waitForTimeout(350);
        const ex = await page.evaluate(() => { const e = document.querySelector('#v-study .ex'); return e ? { sents: e.querySelectorAll('.sent').length, scene: [...e.querySelectorAll('.scene')].map(x => x.textContent.replace(/\s+/g, ' ').trim()), story: !!e.querySelector('.s-story') } : null; });
        if (!ex || ex.sents < 1) exOk = false;
        if (ex && !ex.scene.every(t => /^(청해|독해)/.test(t))) scOk = false;
      }
    }
    await page.click('#v-study [data-act="' + (n % 7 === 3 ? 'ng' : 'ok') + '"] >> visible=true'); await page.waitForTimeout(n % 7 === 3 ? 500 : 380);
    if (n % 7 === 3) { const nx = await page.$('#v-study [data-act="next"] >> visible=true'); if (nx) { await nx.click(); await page.waitForTimeout(380); } }
    const done = await page.evaluate(() => !window.__t.getRun() || window.__t.getRun().ph === 'loop'); if (done) break;
  }
  ok(seen.length >= 20 && seen.every(s => s.good), 'JPT 장 카드 배지 = "JPT 등급" + 번호(JPT n): ' + seen.slice(0, 5).map(s => s.w + '[' + s.tags + ']').join(' '));
  ok(seen.every(s => s.others), '기본·BJT·N3·N2 배지도 그대로 같이 붙음: ' + seen.filter(s => s.tags.split('|').length > 1).slice(0, 4).map(s => s.w + '[' + s.tags + ']').join(' '));
  ok(newSeen > 0 && exOk && catOk && scOk, '새 카드 ' + newSeen + '장: 분류 이름 · 해설 · 예문 장면(청해/독해) 표시');
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(200);
  const prog = await page.evaluate(i => { const c = window.__t.H.ch[i]; return c ? { cur: !!c.cur, k: c.k } : null; }, chs[0].i);
  ok(prog && prog.cur && /^X:/.test(prog.k), 'JPT 장 진행 상태 저장됨');

  // 장 단어 목록: JPT 번호
  await page.evaluate(i => { const b = document.createElement('button'); b.dataset.act = 'chList'; b.dataset.i = i; document.body.appendChild(b); b.click(); b.remove(); }, chs[4].i);
  await page.waitForTimeout(300);
  const nums = await page.$$eval('#slist .row .num', a => a.map(x => x.textContent));
  ok(nums.length === 250 && nums.every((t, i) => t === 'J' + (i + 1)), '장 목록 번호 J1 … J250');
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  // 전체 목록: JPT 거르기
  await page.evaluate(() => { const b = document.createElement('button'); b.dataset.act = 'browse'; document.body.appendChild(b); b.click(); b.remove(); });
  await page.waitForTimeout(250);
  const meta0 = await page.textContent('#bmeta'); ok(meta0.replace(/,/g, '').includes(String(data.words.length + NEWN + BKN)), '전체 목록 = 기존 ' + data.words.length + ' + JPT 새 카드 ' + NEWN + ' + 분카 새 카드 ' + BKN + ': ' + meta0.slice(0, 24));
  await page.click('[data-act="bf"][data-grp="tier"][data-v="JX"]'); await page.waitForTimeout(300);
  const meta = await page.textContent('#bmeta'); ok(meta.replace(/,/g, '').includes(String(N)), '목록 JPT 거르기: ' + meta.slice(0, 20));
  const newIds = PAY.order.filter(id => id >= 30000).slice(0, 3);
  const bn = await page.evaluate(ids => ids.map(id => { const b = document.querySelector('#blist .row[data-id="' + id + '"] .num'); return b ? b.textContent : null; }), newIds);
  ok(bn.every((t, i) => t === 'J' + (PAY.order.indexOf(newIds[i]) + 1)), '새 카드의 목록 번호 = J번호: ' + bn.join(' '));
  await page.click('[data-act="bf"][data-grp="tier"][data-v="S"]'); await page.waitForTimeout(300);
  const metaS = await page.textContent('#bmeta'); ok(metaS.includes(String(data.words.filter(w => w.ord != null && w.t === 'S').length)), '목록 S 거르기는 예전처럼 BJT S만: ' + metaS.slice(0, 20));
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  ok(errs.length === 0, 'no errors (풀림) ' + errs.slice(0, 3).join(' | '));

  // ---------- 4. 다시 열기(주소에 열쇠 없이) ----------
  await page.goto(BASE); await page.waitForSelector('#v-home .book', { state: 'attached' });
  ok((await page.evaluate(() => window.__t.JX.state)) === 'open', '그 뒤로는 평소 주소로 열어도 풀려 있음');
  const res = await page.textContent('#v-home .resume'); ok(res.includes('JPT·1章'), '이어서 하기에 JPT 장: ' + res.replace(/\s+/g, ' ').slice(0, 40));

  // ---------- 5. 진도 보호: 열쇠가 사라진 채로 저장돼도 JPT 기록이 남고, 열쇠가 돌아오면 제자리로 ----------
  const nid = PAY.order.find(id => id >= 30000);
  const before = await page.evaluate(({ i, nid }) => { const t = window.__t; return { ch: JSON.stringify(t.H.ch[i]), w: JSON.stringify(t.H.w[nid] || null), nw: Object.keys(t.H.w).filter(k => +k >= 30000).length }; }, { i: chs[0].i, nid });
  ok(before.nw > 0, '새 카드 기록 ' + before.nw + '개가 쌓여 있음');
  await page.evaluate(() => localStorage.removeItem('bjt500.jxkey.v1'));
  await page.reload(); await page.waitForSelector('#v-home .book', { state: 'attached' });
  ok((await page.evaluate(() => window.__t.JX.state)) === 'locked', '열쇠를 지우면 잠김');
  // 잠긴 채로 기본 장을 조금 공부(저장이 일어남)
  await openFold(page, 'B'); await openFold(page, 'b0');
  const ib = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.basic).i);
  await page.click('#v-home .book[data-i="' + ib + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  for (let n = 0; n < 3; n++) { await page.click('#v-study [data-act="ok"] >> visible=true'); await page.waitForTimeout(380); }
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(200);
  const raw = await page.evaluate(() => { const o = JSON.parse(localStorage.getItem('bjt500.hoedok.v2')); return { zch: Object.keys((o.zz || {}).ch || {}), zw: Object.keys((o.zz || {}).w || {}).length, inW: Object.keys(o.w).filter(k => +k >= 30000).length }; });
  ok(raw.zch.length === 1 && /^X:/.test(raw.zch[0]) && raw.zw === before.nw && raw.inW === 0, '잠긴 채 저장: JPT 장 1개·새 카드 기록 ' + raw.zw + '개를 따로 간직');
  await page.evaluate(k => localStorage.setItem('bjt500.jxkey.v1', k), KEY);
  await page.reload(); await page.waitForSelector('#v-home .book', { state: 'attached' });
  const after = await page.evaluate(({ i, nid }) => { const t = window.__t; return { s: t.JX.state, ch: JSON.stringify(t.H.ch[i]), w: JSON.stringify(t.H.w[nid] || null), nw: Object.keys(t.H.w).filter(k => +k >= 30000).length, zz: JSON.stringify(t.H.zz) }; }, { i: chs[0].i, nid });
  ok(after.s === 'open' && after.ch === before.ch && after.w === before.w && after.nw === before.nw, '열쇠가 돌아오면 JPT 장 진행·새 카드 기록이 그대로 돌아옴');
  ok(after.zz === JSON.stringify({ ch: {}, w: {}, wrp: {}, wrpu: {} }), '돌려놓은 뒤 간직 칸은 비움');
  const bas = await page.evaluate(i => !!(window.__t.H.ch[i] && window.__t.H.ch[i].cur), ib); ok(bas, '그 사이 공부한 기본 장 진행도 그대로');
  ok(errs.length === 0, 'no errors (진도 보호) ' + errs.slice(0, 3).join(' | '));
  await ctx.close();
}

// ---------- 6. 묶음이 뒤에 붙어도 앞 장의 키는 그대로(250 → 500 → 1,580) ----------
if (H250 && H500) {
  const get = async html => { const ctx = await newCtx(); const { page, errs } = await openPage(ctx, BASE + '#jk=' + KEY, fs.readFileSync(html, 'utf8')); const r = await page.evaluate(() => window.__t.CHAPTERS.filter(c => c.jx).map(c => ({ k: c.key, r: c.a + '-' + c.b + ':' + c.kind }))); const nonK = (await keysOf(page)).non; await ctx.close(); return { r, errs, nonK }; };
  const a = await get(H250), b = await get(H500);
  const ctx = await newCtx(); const { page } = await openPage(ctx, BASE + '#jk=' + KEY); const full = await page.evaluate(() => window.__t.CHAPTERS.filter(c => c.jx).map(c => ({ k: c.key, r: c.a + '-' + c.b + ':' + c.kind }))); await ctx.close();
  ok(a.r.length === 5 && a.r.map(x => x.r).join() === '1-50:step,1-100:step,1-150:step,1-200:step,1-250:step', '250개만 있을 때: 장 5개(총정리 없음)');
  ok(b.r.length === 11 && b.r[10].r === '1-500:review', '500개일 때: 장 11개(11章 = 1–500 총정리)');
  ok(a.r.every((x, i) => x.k === b.r[i].k && x.k === full[i].k) && b.r.every((x, i) => x.k === full[i].k), '250 → 500 → 1,580으로 늘어도 앞 장의 키가 같음(진도 유지)');
  ok(JSON.stringify(a.nonK) === JSON.stringify(oldKeys.non) && a.errs.length === 0 && b.errs.length === 0, '작은 묶음에서도 다른 칸 그대로 · 오류 없음');
}

// ---------- 7. 좁은 화면(390px): 배지·거르기 줄이 넘치지 않음 ----------
{
  const ctx = await newCtx({ width: 390, height: 844 }); const { page, errs } = await openPage(ctx, BASE + '#jk=' + KEY);
  await openFold(page, 'X'); await openFold(page, 'x0');
  const i0 = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.jx).i);
  await page.click('#v-home .book[data-i="' + i0 + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  let bad = 0, worst = '', maxTags = 0;
  for (let n = 0; n < 40; n++) {
    const m = await page.evaluate(() => { const top = document.querySelector('#v-study .cf-top'); const tags = [...top.querySelectorAll('.tb-t')].map(x => x.getBoundingClientRect()); const vw = document.documentElement.clientWidth;
      return { over: top.scrollWidth > top.clientWidth + 1 || tags.some(t => t.right > vw + 0.5 || t.left < -0.5), h: Math.max(0, ...tags.map(t => t.height)), n: tags.length, txt: top.textContent.replace(/\s+/g, ' ').slice(0, 40), sx: document.documentElement.scrollWidth > vw + 1 }; });
    maxTags = Math.max(maxTags, m.n);
    if (m.over || m.sx || m.h > 30) { bad++; worst = m.txt; }
    await page.click('#v-study [data-act="ok"] >> visible=true'); await page.waitForTimeout(380);
    if (await page.evaluate(() => !window.__t.getRun())) break;
  }
  ok(bad === 0, '390px: 카드 위 배지(많을 때 ' + maxTags + '개)가 넘치지 않음 ' + (worst ? '(넘침: ' + worst + ')' : ''));
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(200);
  const homeOver = await page.evaluate(() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1); ok(!homeOver, '390px: 홈이 옆으로 넘치지 않음');
  await page.evaluate(() => { const b = document.createElement('button'); b.dataset.act = 'browse'; document.body.appendChild(b); b.click(); b.remove(); });
  await page.waitForTimeout(250);
  const fr = await page.evaluate(() => { const vw = document.documentElement.clientWidth; const bs = [...document.querySelectorAll('#v-browse .frow button')].map(b => b.getBoundingClientRect()); return { n: bs.length, over: bs.some(r => r.right > vw + 0.5 || r.left < -0.5), sx: document.documentElement.scrollWidth > vw + 1 }; });
  ok(fr.n >= 12 && !fr.over && !fr.sx, '390px: 목록 거르기 단추 ' + fr.n + '개가 화면 안에');
  ok(errs.length === 0, 'no errors (390px) ' + errs.slice(0, 2).join(' | '));
  await ctx.close();
}
await browser.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
