#!/usr/bin/env python3
"""12/10 분카 칸 (사용자 12/10 20:17: '분카 필기 대비 250개를 따로 맨 위에, 전부 S급').
 - 자료는 잠그지 않은 묶음(DATA.bk = {order, cards}) — 책 자료가 아니라 새로 고르고 새로 쓴 카드.
 - 홈 맨 위 '분카 단어'. 장 = 250개 안에서 50개씩 누적(1–50 … 1–250). 배지 '분카 S'.
 - 다른 칸과 겹치는 단어는 같은 카드(기록 공유). 새 카드 id는 40000부터.
 - 기본·BJT·N3·N2·JPT·한자 칸의 순서·장 키·표시는 그대로(새 장은 CHAPTERS 맨 뒤에 붙임).
usage: python3 patch_1210.py   (app2.tpl.html 을 고침. 고치기 전 = app2.tpl.pre1210.html)"""
P = '/home/claude/work/app/app2.tpl.html'
s = open(P, encoding='utf-8').read()
assert 'KORDER' not in s, 'already patched'

def rep(old, new, cnt=1):
    global s
    n = s.count(old)
    assert n == cnt, (n, old[:90])
    s = s.replace(old, new)

# ---------- 1. 묶음 풀기(단어 목록에 새 카드 붙이기) — JPT 묶음 다음 ----------
rep("""  delete DATA.jx; delete DATA.jxp;
  return out;
})();
""", """  delete DATA.jx; delete DATA.jxp;
  return out;
})();
/* 12/10 분카 칸: 분카 필기 대비 250개(전부 S급). 잠그지 않은 묶음 DATA.bk = {order, cards} — 새 카드(id 40000~)는 단어 목록 뒤에 붙임 */
const BK_ID0 = 40000;
const BK = (() => {
  const out = {order: [], add: 0};
  const pay = DATA.bk && typeof DATA.bk === 'object' ? DATA.bk : null;
  if (pay && Array.isArray(pay.order) && Array.isArray(DATA.words)) {
    const have = new Set(DATA.words.map(w => w.id));
    (Array.isArray(pay.cards) ? pay.cards : []).forEach(c => {
      if (!c || typeof c !== 'object' || have.has(c.id)) return;
      DATA.words.push(c); have.add(c.id); out.add++;
      (c.kj || []).forEach(k => { const e = DATA.kanji && DATA.kanji[k]; if (e && Array.isArray(e.u) && !e.u.includes(c.id)) e.u.push(c.id); });
    });
    out.order = pay.order.filter((id, i, a) => have.has(id) && a.indexOf(id) === i);
  }
  delete DATA.bk;
  return out;
})();
""")

# ---------- 2. 순서·번호 ----------
rep("""const XTOTAL = XORDER.length;
""", """const XTOTAL = XORDER.length;
/* 12/10 분카 칸: 순서 = 분카 필기에 나올 만한 순(전부 S급) */
const KORDER = BK.order.filter(id => byId.has(id));
const KNO = new Map(KORDER.map((id, i) => [id, i + 1]));
const KTOTAL = KORDER.length;
""")
rep("""XORDER.filter(id => !NO.has(id) && !BNO.has(id) && !LNO.has(id)));""",
    """XORDER.filter(id => !NO.has(id) && !BNO.has(id) && !LNO.has(id)), KORDER.filter(id => !NO.has(id) && !BNO.has(id) && !LNO.has(id) && !XNO.has(id)));""")
rep("""const numLabel = id => [NO.has(id) ? 'No.' + NO.get(id) : '',""",
    """const numLabel = id => [KNO.has(id) ? '분카 ' + KNO.get(id) : '', NO.has(id) ? 'No.' + NO.get(id) : '',""")
rep("""const rowNum = (id, jx) => jx && XNO.has(id) ?""",
    """const rowNum = (id, jx) => jx === 'k' && KNO.has(id) ? '분' + KNO.get(id) : jx && XNO.has(id) ?""")
rep(""": XNO.has(id) ? 'J' + XNO.get(id).n : '';""", """: XNO.has(id) ? 'J' + XNO.get(id).n : KNO.has(id) ? '분' + KNO.get(id) : '';""")
rep(""": LNO.has(id) ? 2000 + (LNO.get(id).L === 3 ? 0 : 2000) + LNO.get(id).n : 9000 + (NO.has(id) ? NO.get(id) : 0);""",
    """: LNO.has(id) ? 2000 + (LNO.get(id).L === 3 ? 0 : 2000) + LNO.get(id).n : KNO.has(id) && !NO.has(id) ? 1300 + KNO.get(id) * 0.3 : 9000 + (NO.has(id) ? NO.get(id) : 0);""")
rep(""": XNO.has(id) ? TOTAL + 3000 + XNO.get(id).n : TOTAL + 5000;""", """: XNO.has(id) ? TOTAL + 3000 + XNO.get(id).n : KNO.has(id) ? TOTAL + 2500 + KNO.get(id) : TOTAL + 5000;""")

# ---------- 3. 장면 이름(새 카드용) ----------
rep("""const SCENE = {p1:['청해','사진 묘사'],""", """const SCENE = {bc:['학교','수업·실습'], bn:['학교','안내문'], bl:['생활','회화'], bf:['패션','설명'], bw:['독해','문장'], p1:['청해','사진 묘사'],""")

# ---------- 4. 장: 250개 안에서 50개씩 누적. CHAPTERS 맨 뒤에 붙여 기존 장 번호를 안 바꿈 ----------
rep("""const BCH0 = CHAPTERS.length, LCH0 = {}, XCH = {i0: -1};""",
    """/* 12/10 분카 칸의 장: 1–50, 1–100 … 1–KTOTAL (50개씩 누적) */
function genBkChapters(total) {
  const list = [];
  if (!total) return list;
  for (let e = Math.min(total, 50); ; e = Math.min(total, e + 50)) { list.push({a: 1, b: e, blk: 'A', kind: 'step', part: 0}); if (e >= total) break; }
  return list;
}
const BCH0 = CHAPTERS.length, LCH0 = {}, XCH = {i0: -1}, KCH = {i0: -1};""")
rep("""jx: true, key: 'X:' + hs(ids) + ':' + c.a + '-' + c.b + ':' + c.kind})); });
})();""", """jx: true, key: 'X:' + hs(ids) + ':' + c.a + '-' + c.b + ':' + c.kind})); });
  KCH.i0 = CHAPTERS.length;
  genBkChapters(KTOTAL).forEach(c => { const ids = KORDER.slice(c.a - 1, c.b); CHAPTERS.push(Object.assign(c, {i: CHAPTERS.length, ids, cnt: ids.length, bk: true, key: 'BK:' + hs(ids) + ':' + c.a + '-' + c.b + ':' + c.kind})); });
})();""")
rep("""const chName = i => { const c = CHAPTERS[i]; return c && c.jx ?""", """const chName = i => { const c = CHAPTERS[i]; return c && c.bk ? '분카·' + (i - KCH.i0 + 1) + '章' : c && c.jx ?""")
rep("""const chRange = c => (c.jx ? 'JPT ' :""", """const chRange = c => (c.bk ? '분카 ' : c.jx ? 'JPT ' :""")
rep("""PARTS.forEach(v => { v.set = new Set(v.ids); });""", """if (KTOTAL) PARTS.set('bk', {name: '분카 단어', ids: KORDER});
PARTS.forEach(v => { v.set = new Set(v.ids); });""")

# ---------- 5. 배지 ----------
rep("""const tagsHTML = id => { const w = byId.get(id), out = [];
""", """const tagsHTML = id => { const w = byId.get(id), out = [];
  if (KNO.has(id)) out.push('<b class="tb-t t-X t-S" title="분카 필기 대비 S급">분카 S</b>');
""")

# ---------- 6. 홈: 맨 위 ----------
rep("""const suggestNext = () => { for (const c of CHAPTERS.filter(c => c.basic).concat(CHAPTERS.filter(c => c.jx),""",
    """const suggestNext = () => { for (const c of CHAPTERS.filter(c => c.bk).concat(CHAPTERS.filter(c => c.basic), CHAPTERS.filter(c => c.jx),""")
rep("""CHAPTERS.filter(c => c.lv === 2), CHAPTERS.filter(c => !c.basic && !c.lv && !c.jx))) {""",
    """CHAPTERS.filter(c => c.lv === 2), CHAPTERS.filter(c => !c.basic && !c.lv && !c.jx && !c.bk))) {""")
rep("""banner + basicHTML() + jxHTML() + partsHTML()""", """banner + bkHTML() + basicHTML() + jxHTML() + partsHTML()""")
rep("""(XTOTAL ? ' + JPT ' + XTOTAL.toLocaleString() + '개' : '') + '</p>'""",
    """(XTOTAL ? ' + JPT ' + XTOTAL.toLocaleString() + '개' : '') + (KTOTAL ? ' + 분카 ' + KTOTAL + '개' : '') + '</p>'""")
rep("""        (XTOTAL ? '<li><b>JPT</b>:""",
    """        (KTOTAL ? '<li><b>분카</b>: 분카 필기 대비 단어 ' + KTOTAL + '개(학교·수업·패션·봉제·소재·생활). 표시의 <b>분카 S</b>는 전부 S급이라는 뜻이에요. 50개씩 늘려 가며 회독하고, 다른 칸과 겹치는 단어는 같은 카드라 기록이 같이 쌓여요.</li>' : '') +
        (XTOTAL ? '<li><b>JPT</b>:""")
rep("""/* 12/1 JPT 창: 기본 바로 아래. 묶음이 없으면 안 보이고, 열쇠가 없으면 한 줄만 */
function jxHTML() {""", """/* 12/10 분카 칸: 홈 맨 위. 250개 한 묶음 안에서 50개씩 쌓아 가며 회독 + 이 묶음 약점 */
function bkHTML() {
  const cs = CHAPTERS.filter(c => c.bk);
  if (!cs.length) return '';
  const wk = PARTS.has('bk') ? partWeak('bk').length : 0;
  return foldHTML('BK', 'grp-bk', '분카 단어', '분카 1–' + KTOTAL, cs, '<p class="part-h">분카 필기 대비 · 학교·수업·패션·봉제·소재·생활 말 ' + KTOTAL + '개 · 전부 S급 · 다른 칸과 겹치는 건 같은 카드 · 50개 단위로 쌓아 가며 회독</p>' +
    pwHTML('bk', wk) + '<div class="books">' + cs.map(c => bookHTML(c)).join('') + '</div>', null, wk);
}
/* 12/1 JPT 창: 기본 바로 아래. 묶음이 없으면 안 보이고, 열쇠가 없으면 한 줄만 */
function jxHTML() {""")
rep("""  const cs = CHAPTERS.filter(c => !c.basic && !c.lv && !c.jx);
  if (!cs.length) return '';""", """  const cs = CHAPTERS.filter(c => !c.basic && !c.lv && !c.jx && !c.bk);
  if (!cs.length) return '';""")

# ---------- 7. 같은 한자 순서 · 다음 장 ----------
rep("""if (ctx.kind === 'ch') { const ch = CHAPTERS[ctx.i]; return !!ch && !ch.basic && !ch.lv && !ch.jx; }""",
    """if (ctx.kind === 'ch') { const ch = CHAPTERS[ctx.i]; return !!ch && !ch.basic && !ch.lv && !ch.jx && !ch.bk; }""")
rep("""const jpt = ids.filter(id => !an.has(id) && (BNO.has(id) || LNO.has(id) || XNO.has(id)))""",
    """const jpt = ids.filter(id => !an.has(id) && (BNO.has(id) || LNO.has(id) || XNO.has(id) || (KNO.has(id) && !NO.has(id))))""")
rep("""const bj = ids.filter(id => !an.has(id) && !BNO.has(id) && !LNO.has(id) && !XNO.has(id))""",
    """const bj = ids.filter(id => !an.has(id) && !BNO.has(id) && !LNO.has(id) && !XNO.has(id) && !(KNO.has(id) && !NO.has(id)))""")
rep("""&& !!nx0.jx === !!c.jx ? nx0 : null;""", """&& !!nx0.jx === !!c.jx && !!nx0.bk === !!c.bk ? nx0 : null;""")

# ---------- 8. 목록 ----------
rep("""c.ids.map(id => rowHTML(id, false, false, !!c.jx)).join('')""", """c.ids.map(id => rowHTML(id, false, false, c.bk ? 'k' : !!c.jx)).join('')""")
rep("""ids.map(id => rowHTML(id, true, sel, /^x\\d+$/.test(g))).join('')""", """ids.map(id => rowHTML(id, true, sel, g === 'bk' ? 'k' : /^x\\d+$/.test(g))).join('')""")
rep("""XTOTAL ? [['JX', 'JPT']] : [])""", """XTOTAL ? [['JX', 'JPT']] : [], KTOTAL ? [['BK', '분카']] : [])""")
rep("""if (B.tier !== 'all' && (B.tier === 'JX' ? !XNO.has(id) :""", """if (B.tier !== 'all' && (B.tier === 'BK' ? !KNO.has(id) : B.tier === 'JX' ? !XNO.has(id) :""")

# ---------- 9. 시험용 창 ----------
rep("""window.__t = {get ui() { return ui; }, JX, XORDER, XNO, XCH, genJxChapters,""", """window.__t = {get ui() { return ui; }, BK, KORDER, KNO, KCH, genBkChapters, JX, XORDER, XNO, XCH, genJxChapters,""")

open(P, 'w', encoding='utf-8').write(s)
print('patched', len(s))
