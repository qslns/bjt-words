# 12/18 JPT S 넘겨보기: JPT S급만 외우기 없이 한 장씩 넘겨 보는 칸(홈의 JPT 단어 바로 아래, JPT가 풀렸을 때만).
# '가볍게 1회독' 화면을 목록만 바꿔 씀(LT = 'lt' BJT 순서 / 'xs' JPT S). 위치는 H.xs에 따로 저장.
# 쓰기: python3 patch_1218.py 파일...   (템플릿·빌드된 index.html 둘 다 같은 코드라 그대로 적용됨)
import sys

def patch(s):
    def rep(a, b, n=1):
        nonlocal s
        assert s.count(a) == n, (s.count(a), a[:80])
        s = s.replace(a, b)

    rep("const XTOTAL = XORDER.length;\n",
        "const XTOTAL = XORDER.length;\n"
        "/* 12/18 JPT S 넘겨보기: 가볍게 1회독 화면을 목록만 바꿔 씀 */\n"
        "const XS = XORDER.filter(id => XNO.get(id).g === 'S');\n"
        "let LT = 'lt'; const LTL = () => LT === 'xs' ? XS : ORDER, LTN = () => LTL().length;\n")
    rep("lt: {pos: 0, done: 0, t: 0, u: 0}, lay: LAYOUT", "lt: {pos: 0, done: 0, t: 0, u: 0}, xs: {pos: 0, done: 0, t: 0, u: 0}, lay: LAYOUT")
    rep("function normH(o) {\n",
        "function cleanXs(x) { x = obj(x); let pos = Math.min(Math.floor(nn(x.pos)), Math.max(0, XS.length - 1)); const k = XS.indexOf(+x.id); if (k >= 0) pos = k; return {pos, id: XS[pos], done: nn(x.done), t: nn(x.t), u: nn(x.u)}; }\n"
        "function normH(o) {\n")
    rep("  h.lt = cleanLt(o.lt);\n",
        "  h.lt = cleanLt(o.lt);\n"
        "  h.xs = XS.length ? cleanXs(o.xs) : Object.assign({pos: 0, done: 0, t: 0, u: 0}, obj(o.xs));\n")
    rep("  if (rlt.u > nn(H.lt && H.lt.u)) { H.lt = rlt; res.changed = true; } else if (nn(H.lt && H.lt.u) > rlt.u) res.localNewer = true;\n",
        "  if (rlt.u > nn(H.lt && H.lt.u)) { H.lt = rlt; res.changed = true; } else if (nn(H.lt && H.lt.u) > rlt.u) res.localNewer = true;\n"
        "  if (XS.length) { const rx = cleanXs(R.xs); if (rx.u > nn(H.xs && H.xs.u)) { H.xs = rx; res.changed = true; } else if (nn(H.xs && H.xs.u) > rx.u) res.localNewer = true; }\n")

    # 가볍게 1회독 함수들: BJT 순서 고정 → 지금 목록(LT)
    a = s.index("let lt0 = 0;\n")
    b = s.index("  if (play && S.auto) sayWord(id);\n}", a)
    blk = s[a:b]
    blk = blk.replace("H.lt", "H[LT]").replace("ORDER[", "LTL()[").replace("TOTAL", "LTN()")
    s = s[:a] + blk + s[b:]
    rep("function openLight(fresh) {\n", "function openLight(fresh, k) {\n  LT = k === 'xs' && XS.length ? 'xs' : 'lt';\n")
    rep("  if (np >= LTN()) {\n",
        "  if (np >= LTN() && LT === 'xs') {\n"
        "    H[LT].done++; H[LT].pos = 0; ltSave();\n"
        "    openModal('<div class=\"dlg\"><div class=\"hanko\" aria-hidden=\"true\">済</div><h2>JPT S 다 봤어요!</h2><p>S급 ' + LTN() + '개를 한 번씩 다 넘겨 봤어요.</p>' +\n"
        "      '<div class=\"dlg-acts\"><button class=\"btn primary\" data-act=\"xsGo\">처음부터 다시 →</button><button class=\"btn\" data-act=\"home\">홈으로</button></div></div>', false);\n"
        "    return;\n  }\n"
        "  if (np >= LTN()) {\n")
    rep("'<div class=\"sb-t\"><b>가볍게 1회독</b><span>반복 없이 한 번씩</span></div>'",
        "'<div class=\"sb-t\"><b>' + (LT === 'xs' ? 'JPT S 넘겨보기' : '가볍게 1회독') + '</b><span>' + (LT === 'xs' ? '외우기 없이 넘기면서' : '반복 없이 한 번씩') + '</span></div>'")
    rep("<span class=\"no\">No.' + NO.get(id) + '</span></div>'",
        "<span class=\"no\">' + (LT === 'xs' ? 'JPT ' + XNO.get(id).n : 'No.' + NO.get(id)) + '</span></div>'")

    # 홈: JPT 단어 바로 아래
    rep("basicHTML() + jxHTML() + partsHTML()", "basicHTML() + jxHTML() + xsHTML() + partsHTML()")
    rep("function basicHTML() {\n",
        "/* 12/18 JPT S 넘겨보기: JPT가 풀렸을 때만. 외우기(알고있음/모르겠음) 없이 한 장씩 넘겨 봄 */\n"
        "function xsHTML() {\n"
        "  if (JX.state !== 'open' || !XS.length) return '';\n"
        "  const x = H.xs || {pos: 0, done: 0}, N = XS.length, started = x.pos > 0 || x.done > 0, p = Math.min(x.pos + 1, N);\n"
        "  return '<section class=\"lite xs\"><div class=\"lite-h\"><b>JPT S 넘겨보기</b><span>JPT S급 ' + N + '개 · 외우기 없이 한 장씩 넘겨 봄 · 뜻·예문이 바로 보임' + (x.done ? ' · ' + x.done + '번 완주' : '') + '</span></div>' +\n"
        "    '<div class=\"lite-p\"><span>' + p + ' / ' + N + '</span><span class=\"lbar\"><i style=\"width:' + (100 * x.pos / N).toFixed(1) + '%\"></i></span><span>' + pct(x.pos, N) + '%</span></div>' +\n"
        "    '<div class=\"lite-acts\"><button class=\"btn stamp big\" data-act=\"xsGo\">' + (started ? '이어서 · ' + p + '번째' : '시작하기') + ' →</button>' + (started ? '<button class=\"btn big\" data-act=\"xsRestart\">처음부터</button>' : '') + '</div></section>';\n"
        "}\n"
        "function basicHTML() {\n")

    # 동작
    rep("    case 'ltGo': openLight(false); break;\n",
        "    case 'ltGo': openLight(false); break;\n"
        "    case 'xsGo': openLight(false, 'xs'); break;\n"
        "    case 'xsRestart': askConfirm('JPT S 넘겨보기를 처음부터?', '지금 위치(' + (H.xs.pos + 1) + '번째)를 버리고 처음부터 봐요. 단어 기록과 약점은 그대로예요.', '처음부터', () => openLight(true, 'xs')); break;\n")
    rep("toast('저장했어요 · No.' + (H.lt.pos + 1) + '부터 이어서 할 수 있어요');",
        "toast('저장했어요 · ' + (LT === 'xs' ? 'JPT S ' + (H[LT].pos + 1) + '번째' : 'No.' + (H[LT].pos + 1)) + '부터 이어서 할 수 있어요');")
    rep("case 'ltStar': { const id = ORDER[H.lt.pos];", "case 'ltStar': { const id = LTL()[H[LT].pos];")
    rep("sayWord(ORDER[H.lt.pos])", "sayWord(LTL()[H[LT].pos])")
    return s

for f in sys.argv[1:]:
    t = open(f, encoding='utf-8').read()
    open(f, 'w', encoding='utf-8').write(patch(t))
    print('patched', f)
