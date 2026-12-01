#!/usr/bin/env python3
"""12/1 JPT 창 (사용자 12/1: '기본 바로 아래에 JPT 창 · JPT 등급은 기본·BJT·N3·N2 등급과 같이 표시').
 - 자료는 잠근 묶음(DATA.jx)으로만 실림. 기기에 저장된 열쇠('#jk=…' 주소를 한 번 열면 저장)로 풀려야 창·단어·순서·등급이 생김.
 - 홈: 기본 바로 아래 'JPT 단어'. 장 = 하루 분량 묶음(250개 4묶음 → 145개 4묶음) 안에서 50개씩 누적 + 부마다 총정리 + 전체.
 - 배지 'JPT S' 식(기존 배지와 같이). 다른 칸과 겹치는 단어는 같은 카드(기록 공유).
 - 진도 보호: 열쇠가 없거나 묶음이 안 풀린 채로 저장돼도 JPT 장·새 단어 기록이 지워지지 않게 따로 간직(zz).
 - 기본·BJT·N3·N2·한자 칸의 순서·장 키·표시는 그대로.
usage: python3 patch_1201.py   (app2.tpl.html 을 고침. 고치기 전 = app2.tpl.pre1201.html)"""
P = '/home/claude/work/app/app2.tpl.html'
s = open(P, encoding='utf-8').read()
assert 'JXK' not in s, 'already patched'

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:90])
    s = s.replace(old, new)

# ---------- 1. 잠근 묶음 풀기 (단어 목록을 만들기 전에) ----------
rep("""const DATA = JSON.parse(document.getElementById('bjt-data').textContent);
""", """const DATA = JSON.parse(document.getElementById('bjt-data').textContent);
/* 12/1 JPT 창: 잠근 묶음(DATA.jx = {n: 논스, c: 암호문})을 이 기기에 저장된 열쇠로 풂(ChaCha20). 열쇠는 '#jk=…'가 붙은 주소를 한 번 열면 저장됨.
   풀리면 새 카드를 단어 목록 뒤에 붙임 — 그 전에는 이 창의 단어·순서·등급이 페이지 어디에도 없음. DATA.jxp = 잠그지 않은 묶음(시험용) */
const JXK = 'bjt500.jxkey.v1', JX_ID0 = 30000;
const JX = (() => {
  const out = {state: 'none', order: [], g: {}, add: 0, fresh: false};
  const b64 = t => { const b = atob(String(t).replace(/-/g, '+').replace(/_/g, '/')), u = new Uint8Array(b.length); for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i); return u; };
  const chacha = (key, nonce, data) => {
    const kd = new DataView(key.buffer, key.byteOffset, 32), nd = new DataView(nonce.buffer, nonce.byteOffset, 12);
    const st = new Uint32Array(16), x = new Uint32Array(16), res = new Uint8Array(data.length), blk = new Uint8Array(64), bd = new DataView(blk.buffer);
    st[0] = 0x61707865; st[1] = 0x3320646e; st[2] = 0x79622d32; st[3] = 0x6b206574;
    for (let i = 0; i < 8; i++) st[4 + i] = kd.getUint32(i * 4, true);
    st[12] = 0; for (let i = 0; i < 3; i++) st[13 + i] = nd.getUint32(i * 4, true);
    const qr = (a, b, c, d) => {
      x[a] += x[b]; x[d] ^= x[a]; x[d] = (x[d] << 16) | (x[d] >>> 16);
      x[c] += x[d]; x[b] ^= x[c]; x[b] = (x[b] << 12) | (x[b] >>> 20);
      x[a] += x[b]; x[d] ^= x[a]; x[d] = (x[d] << 8) | (x[d] >>> 24);
      x[c] += x[d]; x[b] ^= x[c]; x[b] = (x[b] << 7) | (x[b] >>> 25);
    };
    for (let off = 0; off < data.length; off += 64) {
      x.set(st);
      for (let r = 0; r < 10; r++) { qr(0, 4, 8, 12); qr(1, 5, 9, 13); qr(2, 6, 10, 14); qr(3, 7, 11, 15); qr(0, 5, 10, 15); qr(1, 6, 11, 12); qr(2, 7, 8, 13); qr(3, 4, 9, 14); }
      for (let i = 0; i < 16; i++) bd.setUint32(i * 4, (x[i] + st[i]) >>> 0, true);
      const n = Math.min(64, data.length - off);
      for (let i = 0; i < n; i++) res[off + i] = data[off + i] ^ blk[i];
      st[12]++;
    }
    return res;
  };
  let key = '';
  try {
    const m = /[#&]jk=([A-Za-z0-9_-]{43})(?:&|$)/.exec(location.hash || '');
    if (m) { localStorage.setItem(JXK, m[1]); out.fresh = true; try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} }
    key = localStorage.getItem(JXK) || '';
  } catch (e) {}
  let pay = DATA.jxp && typeof DATA.jxp === 'object' ? DATA.jxp : null;
  if (!pay && DATA.jx && DATA.jx.c) {
    out.state = 'locked';
    if (/^[A-Za-z0-9_-]{43}$/.test(key)) {
      out.state = 'bad';
      try { const o = JSON.parse(new TextDecoder('utf-8', {fatal: true}).decode(chacha(b64(key), b64(DATA.jx.n), b64(DATA.jx.c)))); if (o && o.jx === 1) pay = o; } catch (e) {}
    }
  }
  if (pay && Array.isArray(pay.order) && Array.isArray(DATA.words)) {
    const have = new Set(DATA.words.map(w => w.id));
    (Array.isArray(pay.cards) ? pay.cards : []).forEach(c => {
      if (!c || typeof c !== 'object' || have.has(c.id)) return;
      DATA.words.push(c); have.add(c.id); out.add++;
      (c.kj || []).forEach(k => { const e = DATA.kanji && DATA.kanji[k]; if (e && Array.isArray(e.u) && !e.u.includes(c.id)) e.u.push(c.id); });
    });
    out.order = pay.order.filter((id, i, a) => have.has(id) && a.indexOf(id) === i);
    out.g = pay.g && typeof pay.g === 'object' ? pay.g : {};
    out.state = 'open';
  }
  delete DATA.jx; delete DATA.jxp;
  return out;
})();
""")

# ---------- 2. 순서·번호 ----------
rep("""const LTOTAL = LV.reduce((n, L) => n + LORDER[L].length, 0);
""", """const LTOTAL = LV.reduce((n, L) => n + LORDER[L].length, 0);
/* 12/1 JPT 창: 순서 = JPT 출제 등급 높은 순(묶음에 든 순서 그대로). 다른 칸과 겹치는 카드는 같은 카드라 기록이 같이 쌓임 */
const XORDER = JX.order.filter(id => byId.has(id));
const XNO = new Map(XORDER.map((id, i) => [id, {n: i + 1, g: 'SABC'.includes(JX.g[id]) && String(JX.g[id]).length === 1 ? JX.g[id] : ''}]));
const XTOTAL = XORDER.length;
""")
rep("""[].concat(...LV.map(L => LORDER[L])).filter(id => !NO.has(id) && !BNO.has(id)));""",
    """[].concat(...LV.map(L => LORDER[L])).filter(id => !NO.has(id) && !BNO.has(id)), XORDER.filter(id => !NO.has(id) && !BNO.has(id) && !LNO.has(id)));""")
rep("""const numLabel = id => [NO.has(id) ? 'No.' + NO.get(id) : '', BNO.has(id) ? '기본 ' + BNO.get(id) : '', lvLab(id)].filter(Boolean).join(' · ');""",
    """const numLabel = id => [NO.has(id) ? 'No.' + NO.get(id) : '', BNO.has(id) ? '기본 ' + BNO.get(id) : '', XNO.has(id) ? 'JPT ' + XNO.get(id).n : '', lvLab(id)].filter(Boolean).join(' · ');""")
rep("""const rowNum = id => NO.has(id) ? NO.get(id) : BNO.has(id) ? '기' + BNO.get(id) : LNO.has(id) ? 'N' + LNO.get(id).L + '·' + LNO.get(id).n : '';""",
    """const rowNum = (id, jx) => jx && XNO.has(id) ? 'J' + XNO.get(id).n : NO.has(id) ? NO.get(id) : BNO.has(id) ? '기' + BNO.get(id) : LNO.has(id) ? 'N' + LNO.get(id).L + '·' + LNO.get(id).n : XNO.has(id) ? 'J' + XNO.get(id).n : '';""")
rep("""const jptNo = id => BNO.has(id) ? BNO.get(id) : LNO.has(id) ?""",
    """const jptNo = id => BNO.has(id) ? BNO.get(id) : XNO.has(id) ? 1400 + XNO.get(id).n * 0.3 : LNO.has(id) ?""")
rep(""": TOTAL + 5000 + (LNO.has(id) ? (LNO.get(id).L === 3 ? 0 : 5000) + LNO.get(id).n : 0);""",
    """: LNO.has(id) ? TOTAL + 5000 + (LNO.get(id).L === 3 ? 0 : 5000) + LNO.get(id).n : XNO.has(id) ? TOTAL + 3000 + XNO.get(id).n : TOTAL + 5000;""")

# ---------- 3. 분류·장면 이름(새 카드용) ----------
rep("""['gen','일반 어휘']];""", """['gen','일반 어휘'],['j1','한자 1자'],['j2','한자 2자'],['jv','동사'],['jc','복합 동사'],['ja','형용사'],['jd','부사'],['jo','의성어·의태어'],['jg','문법 표현'],['ji','관용 표현'],['jp','속담']];""")
rep("""const SCENE = {""", """const SCENE = {p1:['청해','사진 묘사'], p2:['청해','질의응답'], p3:['청해','회화'], p4:['청해','설명문'], p7:['독해','문장'], p8:['독해','지문'], """)

# ---------- 4. 장 ----------
rep("""const BCH0 = CHAPTERS.length, LCH0 = {};""",
    """/* 12/1 JPT 창의 장: 하루 분량 묶음(250개 4묶음 → 145개 4묶음, 그 뒤는 250개씩) 안에서 50개씩 누적 → 부(1–500 · 501–1,000 · 1,001–1,580 …)마다 총정리 → 전체.
   묶음이 뒤에 더 붙어도 앞 장의 내용(키)은 안 바뀜 */
const jxPartOf = a => a <= 500 ? 0 : a <= 1000 ? 1 : a <= 1580 ? 2 : 3 + Math.floor((a - 1581) / 500);
const jxPartA = p => p === 0 ? 1 : p === 1 ? 501 : p === 2 ? 1001 : 1581 + (p - 3) * 500;
const jxPartB = p => p === 0 ? 500 : p === 1 ? 1000 : p === 2 ? 1580 : 2080 + (p - 3) * 500;
function genJxChapters(total) {
  const list = [], cut = [0, 250, 500, 750, 1000, 1145, 1290, 1435, 1580];
  while (cut[cut.length - 1] < total) cut.push(cut[cut.length - 1] + 250);
  let blkN = 0, lastPart = -1;
  for (let k = 0; k + 1 < cut.length && cut[k] < total; k++) {
    const bs = cut[k] + 1, be = Math.min(total, cut[k + 1]), part = jxPartOf(bs);
    if (part !== lastPart) { blkN = 0; lastPart = part; }
    for (let e = Math.min(be, bs + 49); ; e = Math.min(be, e + 50)) { list.push({a: bs, b: e, blk: blkN % 2 ? 'B' : 'A', kind: 'step', part}); if (e >= be) break; }
    blkN++;
    const more = cut[k + 1] < total;
    if ((!more || jxPartOf(cut[k + 1] + 1) !== part) && be - jxPartA(part) + 1 > 250) list.push({a: jxPartA(part), b: be, blk: 'Z', kind: 'review', part});
  }
  if (total > 500) list.push({a: 1, b: total, blk: 'Z', kind: 'all', part: 0});
  return list;
}
const BCH0 = CHAPTERS.length, LCH0 = {}, XCH = {i0: -1};""")
rep("""lv: L, key: 'N' + L + ':' + hs(ids) + ':' + c.a + '-' + c.b + ':' + c.kind})); }); });
})();""", """lv: L, key: 'N' + L + ':' + hs(ids) + ':' + c.a + '-' + c.b + ':' + c.kind})); }); });
  XCH.i0 = CHAPTERS.length;
  genJxChapters(XTOTAL).forEach(c => { const ids = XORDER.slice(c.a - 1, c.b); CHAPTERS.push(Object.assign(c, {i: CHAPTERS.length, ids, cnt: ids.length, jx: true, key: 'X:' + hs(ids) + ':' + c.a + '-' + c.b + ':' + c.kind})); });
})();""")
rep("""const chName = i => { const c = CHAPTERS[i]; return c && c.lv ?""",
    """const chName = i => { const c = CHAPTERS[i]; return c && c.jx ? 'JPT·' + (i - XCH.i0 + 1) + '章' : c && c.lv ?""")
rep("""const chRange = c => (c.lv ? 'N' + c.lv + ' ' : c.basic ? '기본 ' : 'No.') + c.a + '–' + c.b;""",
    """const chRange = c => (c.jx ? 'JPT ' : c.lv ? 'N' + c.lv + ' ' : c.basic ? '기본 ' : 'No.') + c.a + '–' + c.b;""")
rep("""PARTS.forEach(v => { v.set = new Set(v.ids); });""",
    """for (let p = 0; jxPartA(p) <= XTOTAL; p++) PARTS.set('x' + p, {name: 'JPT ' + (p + 1) + '부', ids: XORDER.slice(jxPartA(p) - 1, jxPartB(p))});
PARTS.forEach(v => { v.set = new Set(v.ids); });""")

# ---------- 5. 진도 보호(zz): 묶음이 안 풀린 채로 저장돼도 JPT 장·새 단어 기록을 버리지 않음 ----------
rep("""const blankH = () => ({ch: {}, w: {}, wr: null, wru: 0, wrp: {}, wrpu: {}, g: {tt: 0, d: {}}, lt: {pos: 0, done: 0, t: 0, u: 0}, lay: LAYOUT, rs: 0, u: 0});""",
    """const blankH = () => ({ch: {}, w: {}, wr: null, wru: 0, wrp: {}, wrpu: {}, g: {tt: 0, d: {}}, lt: {pos: 0, done: 0, t: 0, u: 0}, lay: LAYOUT, rs: 0, u: 0, zz: {ch: {}, w: {}, wrp: {}, wrpu: {}}});""")
rep("""  for (const k in ch) { const c = cleanCh(ch[k]); if (!c) continue; const key = c.k || (lk ? lk[+k] : null); const i = key != null ? KEY2I.get(key) : undefined; if (i != null) { c.k = key; h.ch[i] = c; } }
  const w = obj(o.w);
  for (const k in w) { if (byId.has(+k)) { const c = cleanW(w[k]); if (c) h.w[+k] = c; } }""",
    """  /* 12/1 zz: JPT 묶음이 안 풀린 상태(열쇠 없음 등)에서는 JPT 장(키 'X:')·새 단어(id 30000~)·JPT 부 약점 기록을 손대지 않고 그대로 간직했다가, 풀렸을 때 제자리로 돌려놓음 */
  const zz = obj(o.zz), keepX = JX.state !== 'open';
  const putCh = (raw, k) => { const c = cleanCh(raw); if (!c) return; const key = c.k || (lk ? lk[+k] : null); const i = key != null ? KEY2I.get(key) : undefined;
    if (i != null) { if (!h.ch[i] || c.u >= h.ch[i].u) { c.k = key; h.ch[i] = c; } } else if (keepX && typeof key === 'string' && key.slice(0, 2) === 'X:') h.zz.ch[key] = raw; };
  { const zc = obj(zz.ch); for (const k in zc) putCh(zc[k], k); }
  for (const k in ch) putCh(ch[k], k);
  const w = obj(o.w);
  const putW = (raw, k) => { if (byId.has(+k)) { const c = cleanW(raw); if (c && (!h.w[+k] || c.u >= h.w[+k].u)) h.w[+k] = c; } else if (keepX && +k >= JX_ID0 && raw && typeof raw === 'object') h.zz.w[k] = raw; };
  { const zw = obj(zz.w); for (const k in zw) putW(zw[k], k); }
  for (const k in w) putW(w[k], k);""")
rep("""  { const wp = obj(o.wrp), wpu = obj(o.wrpu); for (const k in wp) if (PARTS.has(k)) { const r = cleanRun(wp[k]); if (r) h.wrp[k] = r; } for (const k in wpu) if (PARTS.has(k)) h.wrpu[k] = nn(wpu[k]); }""",
    """  { const wp = obj(o.wrp), wpu = obj(o.wrpu), zp = obj(zz.wrp), zpu = obj(zz.wrpu), isX = k => keepX && /^x\\d+$/.test(k);
    const putR = (raw, k) => { if (PARTS.has(k)) { const r = cleanRun(raw); if (r) h.wrp[k] = r; } else if (isX(k) && raw && typeof raw === 'object') h.zz.wrp[k] = raw; };
    const putU = (raw, k) => { if (PARTS.has(k)) h.wrpu[k] = Math.max(h.wrpu[k] || 0, nn(raw)); else if (isX(k)) h.zz.wrpu[k] = nn(raw); };
    for (const k in zp) putR(zp[k], k); for (const k in wp) putR(wp[k], k);
    for (const k in zpu) putU(zpu[k], k); for (const k in wpu) putU(wpu[k], k); }""")

# ---------- 6. 배지 ----------
rep("""  if (BNO.has(id)) out.push('<b class="tb-t t-K" title="기본 단어">기본</b>');
""", """  if (BNO.has(id)) out.push('<b class="tb-t t-K" title="기본 단어">기본</b>');
  { const x = XNO.get(id); if (x) out.push('<b class="tb-t t-X' + (x.g === 'S' ? ' t-S' : '') + '" title="JPT' + (x.g ? ' 출제 등급 ' + x.g + '급' : '') + '">JPT' + (x.g ? ' ' + x.g : '') + '</b>'); }
""")
rep(""".t-L.t-S{background:var(--stamp);color:var(--on-stamp);border-color:var(--stamp)}""",
    """.t-L.t-S{background:var(--stamp);color:var(--on-stamp);border-color:var(--stamp)}
.t-X{border-width:2px}
.jx-lock{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 10px;padding:2px}
.jx-lock b{font-size:15px}
.jx-lock span{font-size:13px;color:var(--ink-3)}""")

# ---------- 7. 홈 ----------
rep("""CHAPTERS.filter(c => c.basic).concat(CHAPTERS.filter(c => c.lv === 3), CHAPTERS.filter(c => c.lv === 2), CHAPTERS.filter(c => !c.basic && !c.lv))""",
    """CHAPTERS.filter(c => c.basic).concat(CHAPTERS.filter(c => c.jx), CHAPTERS.filter(c => c.lv === 3), CHAPTERS.filter(c => c.lv === 2), CHAPTERS.filter(c => !c.basic && !c.lv && !c.jx))""")
rep("""banner + basicHTML() + partsHTML() + lvHTML(3) + lvHTML(2) + kzHomeHTML()""",
    """banner + basicHTML() + jxHTML() + partsHTML() + lvHTML(3) + lvHTML(2) + kzHomeHTML()""")
rep("""(LTOTAL ? ' + N3·N2 ' + LTOTAL + '개' : '') + '</p>'""",
    """(LTOTAL ? ' + N3·N2 ' + LTOTAL + '개' : '') + (XTOTAL ? ' + JPT ' + XTOTAL.toLocaleString() + '개' : '') + '</p>'""")
rep("""        (BTOTAL ? '<li><b>0부 · 기본</b>:""",
    """        (XTOTAL ? '<li><b>JPT</b>: JPT에 잘 나오는 말 ' + XTOTAL.toLocaleString() + '개를 등급이 높은 순서로. 표시의 <b>JPT S·A·B·C</b>는 출제 등급이에요(기출에 자주 나오거나 문제의 답을 가르는 말일수록 높아요). 하루 분량 묶음(250개, 뒤쪽은 145개)마다 50개씩 늘려 가며 회독해요. 다른 칸과 겹치는 단어는 같은 카드라 기록이 같이 쌓여요.</li>' : '') +
        (BTOTAL ? '<li><b>0부 · 기본</b>:""")
rep("""function basicHTML() {
  if (!BTOTAL) return '';""", """/* 12/1 JPT 창: 기본 바로 아래. 묶음이 없으면 안 보이고, 열쇠가 없으면 한 줄만 */
function jxHTML() {
  if (JX.state === 'none') return '';
  if (JX.state !== 'open') return '<section class="grp grp-jx"><div class="jx-lock"><b>JPT 단어</b><span>' + (JX.state === 'bad' ? '열쇠가 맞지 않아요 · 받은 열쇠 주소를 이 브라우저에서 다시 한 번 열어 주세요' : '잠겨 있어요 · 받은 열쇠 주소를 이 브라우저에서 한 번 열면 풀려요') + '</span></div></section>';
  const cs = CHAPTERS.filter(c => c.jx);
  if (!cs.length) return '';
  return bigFoldHTML('X', 'grp-jx', 'JPT 단어', 'JPT 1–' + XTOTAL, 'JPT에 잘 나오는 말부터(등급 S → C) · 다른 칸과 겹치는 건 같은 카드 · 하루 분량 묶음 안에서 50개 단위로 쌓아 가며 회독', cs,
    p => ({key: 'x' + p, title: 'JPT ' + (p + 1) + '부', range: 'JPT ' + jxPartA(p) + '–' + Math.min(XTOTAL, jxPartB(p))}), 'JPT 전체 총정리');
}
function basicHTML() {
  if (!BTOTAL) return '';""")
rep("""function partsHTML() {
  const cs = CHAPTERS.filter(c => !c.basic && !c.lv);""", """function partsHTML() {
  const cs = CHAPTERS.filter(c => !c.basic && !c.lv && !c.jx);""")

# ---------- 8. 같은 한자 순서 · 끝 화면 안내 ----------
rep("""if (ctx.kind === 'ch') { const ch = CHAPTERS[ctx.i]; return !!ch && !ch.basic && !ch.lv; }""",
    """if (ctx.kind === 'ch') { const ch = CHAPTERS[ctx.i]; return !!ch && !ch.basic && !ch.lv && !ch.jx; }""")
rep("""  return NO.has(w.id) && !BNO.has(w.id) && !LNO.has(w.id);
}""", """  return NO.has(w.id) && !BNO.has(w.id) && !LNO.has(w.id) && !XNO.has(w.id);
}""")
rep("""const jpt = ids.filter(id => !an.has(id) && (BNO.has(id) || LNO.has(id)))""",
    """const jpt = ids.filter(id => !an.has(id) && (BNO.has(id) || LNO.has(id) || XNO.has(id)))""")
rep("""const bj = ids.filter(id => !an.has(id) && !BNO.has(id) && !LNO.has(id))""",
    """const bj = ids.filter(id => !an.has(id) && !BNO.has(id) && !LNO.has(id) && !XNO.has(id))""")
rep("""nx = nx0 && !!nx0.basic === !!c.basic && (nx0.lv || 0) === (c.lv || 0) ? nx0 : null;""",
    """nx = nx0 && !!nx0.basic === !!c.basic && (nx0.lv || 0) === (c.lv || 0) && !!nx0.jx === !!c.jx ? nx0 : null;""")
rep("""if (c.kind === 'all') guide = (c.lv ?""", """if (c.kind === 'all') guide = (c.jx ? 'JPT ' + XTOTAL : c.lv ?""")

# ---------- 9. 목록 ----------
rep("""function rowHTML(id, withDel, pick) {""", """function rowHTML(id, withDel, pick, jx) {""")
rep("""(pick ? '<i class="ck"></i>' : rowNum(id))""", """(pick ? '<i class="ck"></i>' : rowNum(id, jx))""")
rep("""ids.map(id => rowHTML(id, true, sel)).join('')""", """ids.map(id => rowHTML(id, true, sel, /^x\\d+$/.test(g))).join('')""")
rep("""c.ids.map(id => rowHTML(id, false)).join('')""", """c.ids.map(id => rowHTML(id, false, false, !!c.jx)).join('')""")
rep("""LORDER[2].length ? [['N2', 'N2']] : [])""", """LORDER[2].length ? [['N2', 'N2']] : [], XTOTAL ? [['JX', 'JPT']] : [])""")
rep("""if (B.tier !== 'all' && (B.tier === 'K' ? !BNO.has(id) :""", """if (B.tier !== 'all' && (B.tier === 'JX' ? !XNO.has(id) : B.tier === 'K' ? !BNO.has(id) :""")

# ---------- 10. 시험용 창 ----------
rep("""window.__t = {get ui() { return ui; }, CHAPTERS,""", """window.__t = {get ui() { return ui; }, JX, XORDER, XNO, XCH, genJxChapters, tagsHTML, PARTS, CHAPTERS,""")

open(P, 'w', encoding='utf-8').write(s)
print('patched', len(s))
