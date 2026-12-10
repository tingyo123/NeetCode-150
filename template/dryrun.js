/* 互動 Dry Run 播放器：資料由建置時以 sys.settrace 實際執行 Python 解法產生，這裡只負責呈現。
   步驟 k = 「剛執行完第 L 行」；狀態為執行該行之後的所有呼叫框、變數與物件。 */
(function () {
  "use strict";
  var d = document;
  var secs = d.querySelectorAll("section.dr");
  if (!secs.length || !window.JSON) return;

  var ICON = {
    first: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2h2v12H3zM14 2v12L6 8z"/></svg>',
    prev: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M12 2v12L3 8z"/></svg>',
    next: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2v12l9-6z"/></svg>',
    last: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M11 2h2v12h-2zM2 2v12l8-6z"/></svg>',
    play: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2v12l9-6z"/></svg>',
    pause: '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 2h4v12H3zM9 2h4v12H9z"/></svg>'
  };

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return c === "&" ? "&amp;" : c === "<" ? "&lt;" : c === ">" ? "&gt;" : "&quot;";
    });
  }
  function md(s) {
    return esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
  }
  function J(v) { return JSON.stringify(v); }
  function isObj(v) { return v !== null && typeof v === "object"; }
  function isScalar(v) { return !isObj(v) || v.r !== undefined; }
  function isRef(v) { return isObj(v) && v.R !== undefined; }
  function seq(v) { return isObj(v) ? (v.L || v.T || null) : null; }

  for (var i = 0; i < secs.length; i++) {
    try { init(secs[i]); } catch (e) { if (window.console) console.warn("dry run", e); }
  }

  function init(sec) {
    var data = JSON.parse(sec.querySelector(".dr-data").textContent);
    var P = data.pool, S = data.steps, N = S.length, V = data.view || {}, KIND = data.kinds;
    var bar = sec.querySelector(".dr-bar"), side = sec.querySelector(".dr-side");
    var sayEl = sec.querySelector(".dr-say"), stEl = sec.querySelector(".dr-state");
    var codeW = sec.querySelector(".dr-codew"), sum = sec.querySelector(".dr-sum");
    var lineEls = {}, ls = sec.querySelectorAll(".dr-code .ln");
    for (var a = 0; a < ls.length; a++) lineEls[ls[a].getAttribute("data-l")] = ls[a];
    function lineText(l) {
      var el = lineEls[l]; if (!el) return "";
      return el.textContent.replace(/^\d+/, "").replace(/\s+#[^'"]*$/, "").trim();
    }

    var keySteps = [];
    for (var k = 0; k < N; k++) {
      var nn = S[k].n || [], hasKey = false;
      for (var q = 0; q < nn.length; q++) if (nn[q][0]) hasKey = true;
      if (hasKey || S[k].q) keySteps.push(k + 1);
    }

    sec.classList.add("on");
    bar.hidden = false; side.hidden = false;
    bar.innerHTML =
      '<div class="dr-ctl">' +
      '<button type="button" data-a="first" title="回到開頭（Home）" aria-label="回到開頭">' + ICON.first + '</button>' +
      '<button type="button" data-a="prev" title="上一步（←）" aria-label="上一步">' + ICON.prev + '</button>' +
      '<button type="button" data-a="play" class="dr-play" title="自動播放（空白鍵）" aria-label="自動播放">' + ICON.play + '<span>播放</span></button>' +
      '<button type="button" data-a="next" class="dr-nextb" title="下一步（→）" aria-label="下一步"><span>下一步</span>' + ICON.next + '</button>' +
      '<button type="button" data-a="last" title="跳到結尾（End）" aria-label="跳到結尾">' + ICON.last + '</button>' +
      '<span class="dr-pos" aria-live="off"></span></div>';
    var bar2 = d.createElement("div");
    bar2.className = "dr-bar2";
    var ticks = "";
    for (var t = 0; t < keySteps.length; t++) {
      ticks += '<i class="' + (S[keySteps[t] - 1].q ? "tq" : "tk") + '" style="left:' + (N > 1 ? (keySteps[t] - 1) / (N - 1) * 100 : 0).toFixed(2) + '%"></i>';
    }
    bar2.innerHTML =
      '<div class="dr-track"><input type="range" min="0" max="' + N + '" value="0" step="1" aria-label="跳到第幾步"><div class="dr-ticks" aria-hidden="true">' + ticks + '</div></div>' +
      '<div class="dr-opt">' +
      '<button type="button" data-a="pk" title="上一個關鍵步驟（決策、不變量、剪枝、易錯、預測）">‹ ◆ 關鍵步</button>' +
      '<button type="button" data-a="nk" title="下一個關鍵步驟（決策、不變量、剪枝、易錯、預測）">關鍵步 ◆ ›</button>' +
      '<label class="dr-chk" title="前進到預測步驟時先作答"><input type="checkbox" class="dr-pred" checked> 預測</label>' +
      '<label class="dr-spd"><span>速度</span><select aria-label="播放速度"><option value="1700">0.5×</option><option value="950" selected>1×</option><option value="480">2×</option><option value="220">4×</option></select></label>' +
      '</div>';
    bar.parentNode.insertBefore(bar2, bar.nextSibling);
    var range = bar2.querySelector("input[type=range]"), pred = bar2.querySelector(".dr-pred");
    var speed = bar2.querySelector("select"), posEl = bar.querySelector(".dr-pos");
    var playBtn = bar.querySelector(".dr-play");

    var pos = 0, asking = 0, answers = {}, timer = null, openF = {};

    /* ---------- 狀態解碼 ---------- */
    function frames(st) {
      var out = [];
      for (var i = 0; i < st.s.length; i++) {
        var f = P[st.s[i]], vars = {}, order = [];
        for (var j = 0; j < f[3].length; j++) { vars[f[3][j][0]] = P[f[3][j][1]]; order.push(f[3][j][0]); }
        out.push({ fid: f[0], name: f[1], args: f[2], vars: vars, order: order, raw: f[3] });
      }
      return out;
    }
    function heapOf(st) {
      var h = {};
      if (st) for (var i = 0; i < st.h.length; i++) h[st.h[i][0]] = { e: P[st.h[i][1]], id: st.h[i][1] };
      return h;
    }
    function kindOf(e) {
      var names = {};
      for (var i = 0; i < e.a.length; i++) names[e.a[i][0]] = 1;
      if ("left" in names && "right" in names && "val" in names) return "tree";
      if ("next" in names) return "ln";
      return "obj";
    }
    function attr(e, n) {
      for (var i = 0; i < e.a.length; i++) if (e.a[i][0] === n) return e.a[i][1];
      return undefined;
    }

    /* ---------- Python 風格的字串表示 ---------- */
    var H = {};
    function pyStr(s) {
      var q = s.indexOf("'") >= 0 && s.indexOf('"') < 0 ? '"' : "'";
      return q + s.replace(/\\/g, "\\\\").replace(new RegExp(q, "g"), "\\" + q).replace(/\n/g, "\\n") + q;
    }
    function refLabel(n) {
      var o = H[n]; if (!o) return "#" + n;
      var e = o.e, v = attr(e, "val"), kk = attr(e, "key");
      var lab = e.c + "#" + n;
      if (kk !== undefined && isScalar(kk)) lab += "(" + repr(kk, 12) + (v !== undefined && isScalar(v) ? ":" + repr(v, 12) : "") + ")";
      else if (v !== undefined && isScalar(v)) lab += "(" + repr(v, 12) + ")";
      return lab;
    }
    function repr(v, max) {
      var s = repr0(v);
      return max && s.length > max ? s.slice(0, max - 1) + "…" : s;
    }
    function repr0(v) {
      if (v === undefined) return "?";
      if (v === null) return "None";
      if (v === true) return "True";
      if (v === false) return "False";
      if (typeof v === "number") return String(v);
      if (typeof v === "string") return pyStr(v);
      if (v.r !== undefined) return v.r;
      if (v.R !== undefined) return refLabel(v.R);
      var parts = [], i;
      if (v.L) {
        for (i = 0; i < v.L.length; i++) parts.push(repr0(v.L[i]));
        return v.c ? v.c + "([" + parts.join(", ") + "])" : "[" + parts.join(", ") + "]";
      }
      if (v.T) {
        for (i = 0; i < v.T.length; i++) parts.push(repr0(v.T[i]));
        return "(" + parts.join(", ") + (v.T.length === 1 ? ",)" : ")");
      }
      if (v.S) {
        for (i = 0; i < v.S.length; i++) parts.push(repr0(v.S[i]));
        if (!parts.length) return v.c ? v.c + "()" : "set()";
        return v.c ? v.c + "({" + parts.join(", ") + "})" : "{" + parts.join(", ") + "}";
      }
      if (v.D) {
        for (i = 0; i < v.D.length; i++) parts.push(repr0(v.D[i][0]) + ": " + repr0(v.D[i][1]));
        var body = "{" + parts.join(", ") + "}";
        return v.c ? v.c + "(" + body + ")" : body;
      }
      return "?";
    }

    /* ---------- 變更描述 ---------- */
    function diff(name, a, b, out) {
      if (out.length > 7) return;
      if (J(a) === J(b)) return;
      if (a === undefined) { out.push(name + " = " + repr(b, 60)); return; }
      var sa = seq(a), sb = seq(b), i;
      if (sa && sb && (a.c || "") === (b.c || "")) {
        var eq = function (x, y, n) { for (var t = 0; t < n; t++) if (J(x[t]) !== J(y[t])) return false; return true; };
        if (sb.length === sa.length + 1 && eq(sa, sb, sa.length)) { out.push(name + " 尾端加入 " + repr(sb[sb.length - 1], 40)); return; }
        if (sb.length === sa.length - 1 && eq(sa, sb, sb.length)) { out.push(name + " 移除尾端 " + repr(sa[sa.length - 1], 40)); return; }
        if (sb.length === sa.length - 1 && eq(sa.slice(1), sb, sb.length)) { out.push(name + " 移除開頭 " + repr(sa[0], 40)); return; }
        if (sb.length === sa.length + 1 && eq(sa, sb.slice(1), sa.length)) { out.push(name + " 開頭加入 " + repr(sb[0], 40)); return; }
        if (sa.length === sb.length) {
          for (i = 0; i < sa.length; i++) diff(name + "[" + i + "]", sa[i], sb[i], out);
          return;
        }
      }
      if (isObj(a) && isObj(b) && a.D && b.D) {
        var ma = {}, mb = {};
        for (i = 0; i < a.D.length; i++) ma[J(a.D[i][0])] = a.D[i];
        for (i = 0; i < b.D.length; i++) mb[J(b.D[i][0])] = b.D[i];
        for (i = 0; i < b.D.length; i++) {
          var key = J(b.D[i][0]);
          if (!(key in ma)) out.push(name + "[" + repr(b.D[i][0], 20) + "] = " + repr(b.D[i][1], 40));
          else diff(name + "[" + repr(b.D[i][0], 20) + "]", ma[key][1], b.D[i][1], out);
        }
        for (i = 0; i < a.D.length; i++) if (!(J(a.D[i][0]) in mb)) out.push("刪除 " + name + "[" + repr(a.D[i][0], 20) + "]");
        return;
      }
      if (isObj(a) && isObj(b) && a.S && b.S) {
        var sa2 = {}, sb2 = {};
        for (i = 0; i < a.S.length; i++) sa2[J(a.S[i])] = 1;
        for (i = 0; i < b.S.length; i++) sb2[J(b.S[i])] = 1;
        for (i = 0; i < b.S.length; i++) if (!sa2[J(b.S[i])]) out.push(name + " 加入 " + repr(b.S[i], 30));
        for (i = 0; i < a.S.length; i++) if (!sb2[J(a.S[i])]) out.push(name + " 移除 " + repr(a.S[i], 30));
        return;
      }
      out.push(name + "：" + repr(a, 40) + " → " + repr(b, 60));
    }

    /* ---------- 值的呈現 ---------- */
    function frameVal(fr, name) {
      return fr && fr.vars.hasOwnProperty(name) ? fr.vars[name] : undefined;
    }
    function lookup(ctx, name) {
      var v = frameVal(ctx.top, name);
      if (v === undefined) v = frameVal(ctx.fr, name);
      if (v === undefined && ctx.all) for (var i = ctx.all.length - 1; i >= 0 && v === undefined; i--) v = frameVal(ctx.all[i], name);
      return v;
    }
    function cellsHTML(name, arr, prev, ctx, isStr) {
      var cfg = V[name] || {}, ptr = cfg.ptr || [], marks = {}, extra = [], i, n = arr.length;
      for (i = 0; i < ptr.length; i++) {
        var pv = lookup(ctx, ptr[i]);
        if (typeof pv !== "number") continue;
        if (pv >= 0 && pv <= n) (marks[pv] = marks[pv] || []).push(ptr[i]);
        else extra.push(ptr[i] + "=" + pv);
      }
      var w = cfg.win, lo = null, hi = null;
      if (w) {
        lo = lookup(ctx, w[0]); hi = lookup(ctx, w[1]);
        if (typeof lo !== "number" || typeof hi !== "number") lo = hi = null;
      }
      var ps = prev === undefined ? null : (isStr ? (typeof prev === "string" ? prev.split("") : null) : seq(prev));
      var h = '<div class="dr-arr' + (isStr ? " str" : "") + '">';
      var cnt = marks[n] ? n + 1 : n;
      for (i = 0; i < cnt; i++) {
        var cls = "dr-c";
        if (i >= n) cls += " ghost";
        else if (ps && (i >= ps.length || J(ps[i]) !== J(arr[i]))) cls += " chg";
        if (lo !== null && i >= lo && i <= hi && i < n) cls += " win";
        if (marks[i]) cls += " ptr";
        var val = i < n ? (isStr ? esc(arr[i]) : esc(repr(arr[i], isObj(arr[i]) && arr[i].T ? 26 : 14))) : "∅";
        h += '<span class="' + cls + '"><i>' + i + '</i><b>' + val + '</b>' + (marks[i] ? '<u>' + esc(marks[i].join(" ")) + '</u>' : "") + '</span>';
      }
      if (!n && !marks[0]) h += '<span class="dr-empty">' + (isStr ? "''" : "[]") + '</span>';
      h += "</div>";
      if (extra.length) h += '<div class="dr-x">' + esc(extra.join("　")) + "</div>";
      return h;
    }
    function matrixHTML(name, rows, prev, ctx) {
      var cfg = V[name] || {}, cells = cfg.cell || [], hl = {}, i, j;
      if (cells.length && typeof cells[0] === "string") cells = [cells];
      for (i = 0; i < cells.length; i++) {
        var r = lookup(ctx, cells[i][0]), c = lookup(ctx, cells[i][1]);
        if (typeof r === "number" && typeof c === "number") hl[r + "," + c] = (cells[i][2] || cells[i][0] + "," + cells[i][1]);
      }
      var pr = seq(prev), width = 0;
      for (i = 0; i < rows.length; i++) width = Math.max(width, seq(rows[i]).length);
      var h = '<div class="dr-scroll"><table class="dr-mx"><tr><th></th>';
      for (j = 0; j < width; j++) h += "<th>" + j + "</th>";
      h += "</tr>";
      for (i = 0; i < rows.length; i++) {
        var row = seq(rows[i]), prow = pr && pr[i] ? seq(pr[i]) : null;
        h += "<tr><th>" + i + "</th>";
        for (j = 0; j < width; j++) {
          var cls = [];
          if (j >= row.length) { h += "<td></td>"; continue; }
          if (prow && (j >= prow.length || J(prow[j]) !== J(row[j]))) cls.push("chg");
          if (hl[i + "," + j]) cls.push("cur");
          h += '<td' + (cls.length ? ' class="' + cls.join(" ") + '"' : "") + (hl[i + "," + j] ? ' title="' + esc(hl[i + "," + j]) + '"' : "") + ">" + esc(repr(row[j], 10)) + "</td>";
        }
        h += "</tr>";
      }
      return h + "</table></div>";
    }
    function dictHTML(v, prev) {
      var pm = {}, i, h = '<div class="dr-kvs">';
      if (prev && prev.D) for (i = 0; i < prev.D.length; i++) pm[J(prev.D[i][0])] = J(prev.D[i][1]);
      if (v.c) h += '<span class="dr-cls">' + esc(v.c) + "</span>";
      for (i = 0; i < v.D.length; i++) {
        var key = J(v.D[i][0]), cls = "dr-kv";
        if (prev && prev.D) { if (!(key in pm)) cls += " new"; else if (pm[key] !== J(v.D[i][1])) cls += " chg"; }
        h += '<span class="' + cls + '"><i>' + esc(repr(v.D[i][0], 24)) + "</i>" + esc(repr(v.D[i][1], 60)) + "</span>";
      }
      if (!v.D.length) h += '<span class="dr-empty">{}</span>';
      return h + "</div>";
    }
    function setHTML(v, prev) {
      var pm = {}, i, h = '<div class="dr-kvs set">';
      if (prev && prev.S) for (i = 0; i < prev.S.length; i++) pm[J(prev.S[i])] = 1;
      for (i = 0; i < v.S.length; i++) {
        h += '<span class="dr-kv' + (prev && prev.S && !pm[J(v.S[i])] ? " new" : "") + '">' + esc(repr(v.S[i], 40)) + "</span>";
      }
      if (!v.S.length) h += '<span class="dr-empty">set()</span>';
      return h + "</div>";
    }
    var G = { inc: {}, reach: {}, done: {}, lab: {} };
    function refsIn(v, out) {
      if (!isObj(v)) return;
      if (v.R !== undefined) { out.push(v.R); return; }
      var s = v.L || v.T || v.S, i;
      if (s) for (i = 0; i < s.length; i++) refsIn(s[i], out);
      if (v.D) for (i = 0; i < v.D.length; i++) { refsIn(v.D[i][0], out); refsIn(v.D[i][1], out); }
    }
    function prepObjs(fs) {
      G = { inc: {}, reach: {}, done: {}, lab: labelsFor(fs) };
      var n, i, out;
      for (n in H) { out = []; for (i = 0; i < H[n].e.a.length; i++) refsIn(H[n].e.a[i][1], out); for (i = 0; i < out.length; i++) if (+out[i] !== +n) G.inc[out[i]] = 1; }
      var stack = [];
      for (n in H) if (!G.inc[n]) stack.push(+n);
      while (stack.length) {
        var x = stack.pop();
        if (G.reach[x] || !H[x]) continue;
        G.reach[x] = 1; out = [];
        for (i = 0; i < H[x].e.a.length; i++) refsIn(H[x].e.a[i][1], out);
        for (i = 0; i < out.length; i++) stack.push(out[i]);
      }
    }
    /* 物件：self 以「屬性列」呈現；其餘物件（Trie 節點、圖節點等）以縮排樹呈現，深層巢狀也不會撐破版面 */
    function objHTML(n, prevH, ctx) {
      var o = H[n];
      if (!o) return "<code>#" + n + "</code>";
      G.done[n] = 1;
      var e = o.e, po = prevH && prevH[n] ? prevH[n].e : null;
      var h = '<div class="dr-obj' + (po && prevH[n].id !== o.id ? " chg" : "") + '"><div class="dr-oh">' + esc(e.c + "#" + n) + "</div>";
      for (var i = 0; i < e.a.length; i++) {
        var nm = e.a[i][0], val = e.a[i][1], pv = po ? attr(po, nm) : undefined;
        h += '<div class="dr-v' + (po && J(pv) !== J(val) ? " chg" : "") + '"><span class="dr-vn">' + esc(nm) + "</span><div class=\"dr-vv\">" + objVal(val, pv, prevH, "self." + nm, ctx) + "</div></div>";
      }
      return h + "</div>";
    }
    function isObjRef(v) { return isRef(v) && H[v.R] && kindOf(H[v.R].e) === "obj"; }
    function edgesOf(v) {
      var out = [], i;
      if (isObjRef(v)) return [["", v.R]];
      if (isObj(v) && v.D && v.D.length) {
        for (i = 0; i < v.D.length; i++) { if (!isObjRef(v.D[i][1])) return null; out.push([repr(v.D[i][0], 16), v.D[i][1].R]); }
        return out;
      }
      var s = seq(v);
      if (s && s.length) {
        for (i = 0; i < s.length; i++) { if (!isObjRef(s[i])) return null; out.push(["[" + i + "]", s[i].R]); }
        return out;
      }
      return null;
    }
    function otree(n, edge, prevH, depth) {
      var o = H[n];
      if (!o) return "";
      if (G.done[n] || depth > 12) return '<div class="dr-oe"><div class="dr-on ref">' + (edge ? "<i>" + esc(edge) + " →</i>" : "") + "↺ " + esc(refLabel(n)) + "</div></div>";
      G.done[n] = 1;
      var e = o.e, ch = prevH && (!prevH[n] || prevH[n].id !== o.id), lb = labHTML(G.lab, n), sc = [], kids = "";
      for (var i = 0; i < e.a.length; i++) {
        var nm = e.a[i][0], val = e.a[i][1], ed = edgesOf(val);
        if (ed) {
          for (var k = 0; k < ed.length; k++) kids += otree(ed[k][1], ed[k][0] || nm, prevH, depth + 1);
        } else if (isObj(val) && val.D && !val.D.length && /child|next|neigh|adj/.test(nm)) {
          continue;
        } else sc.push('<span class="dr-oa">' + esc(nm) + "=" + esc(repr(val, 60)) + "</span>");
      }
      return '<div class="dr-oe"><div class="dr-on' + (ch ? " chg" : "") + (lb ? " lab" : "") + '">' + (edge ? "<i>" + esc(edge) + " →</i>" : "") +
        "<b>" + esc(e.c + "#" + n) + "</b>" + sc.join("") + (lb ? '<span class="dr-olab">← ' + lb + "</span>" : "") + "</div>" +
        (kids ? '<div class="dr-ok">' + kids + "</div>" : "") + "</div>";
    }
    function objVal(val, pv, prevH, name, ctx) {
      var ed = edgesOf(val);
      if (ed) {
        var h = '<div class="dr-ot">';
        for (var i = 0; i < ed.length; i++) h += otree(ed[i][1], ed[i][0], prevH, 0);
        return h + "</div>";
      }
      return valHTML(name || "", val, pv, ctx || null);
    }
    function heapSVG(arr, prev) {
      var n = arr.length;
      if (!n) return "";
      var lv = Math.floor(Math.log(n) / Math.LN2) + 1, W = Math.max(Math.pow(2, lv - 1) * 46, 60), HH = 46, i;
      var ps = prev ? seq(prev) : null;
      function xy(k) { var L = Math.floor(Math.log(k + 1) / Math.LN2), p = k - (Math.pow(2, L) - 1); return [(p + 0.5) * W / Math.pow(2, L), 18 + L * HH]; }
      var s = '<div class="dr-scroll"><svg class="dr-tsvg dr-hsvg" width="' + W + '" height="' + (lv * HH) + '" viewBox="0 0 ' + W + " " + (lv * HH) + '" role="img" aria-label="堆積的樹狀結構">';
      for (i = 1; i < n; i++) { var a = xy(i), b = xy((i - 1) >> 1); s += '<line x1="' + a[0] + '" y1="' + a[1] + '" x2="' + b[0] + '" y2="' + b[1] + '"/>'; }
      for (i = 0; i < n; i++) {
        var c = xy(i), ch = ps && (i >= ps.length || J(ps[i]) !== J(arr[i]));
        s += '<g class="tn' + (i === 0 ? " lab" : "") + (ch ? " chg" : "") + '"><circle cx="' + c[0] + '" cy="' + c[1] + '" r="15"/><text x="' + c[0] + '" y="' + (c[1] + 4) + '" text-anchor="middle">' + esc(repr(arr[i], 7)) + "</text></g>";
      }
      return s + "</svg></div>";
    }
    function valHTML(name, v, prev, ctx) {
      var s = seq(v);
      if (typeof v === "string" && V[name] && ctx) return cellsHTML(name, v.split(""), prev, ctx, true);
      if (s && !(v.T)) {
        var allScalar = true, allRows = s.length > 0, i;
        for (i = 0; i < s.length; i++) {
          if (!isScalar(s[i]) && !(isObj(s[i]) && s[i].T && s[i].T.length <= 3)) allScalar = false;
          var r = seq(s[i]);
          if (!r || s[i].T) { allRows = false; } else for (var j = 0; j < r.length; j++) if (!isScalar(r[j])) allRows = false;
        }
        if (allRows && ctx) return (v.c ? '<span class="dr-cls">' + esc(v.c) + "</span>" : "") + matrixHTML(name, s, prev, ctx);
        if (allScalar && ctx) return (v.c ? '<span class="dr-cls">' + esc(v.c) + "</span>" : "") + cellsHTML(name, s, prev, ctx, false) +
          (V[name] && V[name].heap && s.length > 1 ? heapSVG(s, prev) : "");
      }
      if (isObj(v) && v.D) return dictHTML(v, prev);
      if (isObj(v) && v.S) return setHTML(v, prev);
      if (isObjRef(v) && name === "self") return objHTML(v.R, ctx ? ctx.prevH : null, ctx);
      return '<code class="dr-val' + (isRef(v) ? " dr-ref" : "") + '">' + esc(repr(v, 400)) + "</code>";
    }

    /* ---------- 鏈結串列與二元樹 ---------- */
    function labelsFor(fs) {
      var lab = {};
      function add(n, name, lvl) { (lab[n] = lab[n] || []).push({ n: name, lvl: lvl }); }
      for (var i = fs.length - 1; i >= 0; i--) {
        var top = i === fs.length - 1;
        for (var j = 0; j < fs[i].order.length; j++) {
          var nm = fs[i].order[j], v = fs[i].vars[nm];
          if (isRef(v)) {
            if (nm === "self" && H[v.R]) {
              var e = H[v.R].e;
              for (var a = 0; a < e.a.length; a++) if (isRef(e.a[a][1]) && top) add(e.a[a][1].R, "self." + e.a[a][0], 1);
            } else add(v.R, nm, top ? 1 : 2);
          }
        }
      }
      return lab;
    }
    function labHTML(lab, n) {
      var L = lab[n]; if (!L) return "";
      var top = [], low = 0;
      for (var i = 0; i < L.length; i++) { if (L[i].lvl === 1) top.push(L[i].n); else low++; }
      return (top.length ? esc(top.join(", ")) : "") + (low && !top.length ? "堆疊中" : "");
    }
    function structHTML(fs, prevH) {
      var lns = [], trees = [], n, i, inc = {}, out = "";
      for (n in H) {
        var k = kindOf(H[n].e);
        if (k === "ln") lns.push(+n); else if (k === "tree") trees.push(+n);
      }
      var objs = [], selfs = {};
      for (i = 0; i < fs.length; i++) if (isRef(fs[i].vars.self)) selfs[fs[i].vars.self.R] = 1;
      for (n in H) if (kindOf(H[n].e) === "obj" && !selfs[n] && !G.done[n] && (!G.inc[n] || !G.reach[n])) objs.push(+n);
      if (!lns.length && !trees.length && !objs.length) return "";
      var lab = labelsFor(fs);
      function changed(n) { return prevH && (!prevH[n] || prevH[n].id !== H[n].id); }
      if (lns.length) {
        for (i = 0; i < lns.length; i++) { var nx = attr(H[lns[i]].e, "next"); if (isRef(nx)) inc[nx.R] = 1; }
        var heads = [], seenN = {};
        for (i = 0; i < lns.length; i++) if (!inc[lns[i]]) heads.push(lns[i]);
        var chains = [];
        var walk = function (h) {
          var c = [], cur = h, cyc = null;
          while (cur !== null) {
            if (seenN[cur]) { cyc = cur; break; }
            seenN[cur] = 1; c.push(cur);
            var nxt = H[cur] ? attr(H[cur].e, "next") : null;
            cur = isRef(nxt) && H[nxt.R] ? nxt.R : null;
          }
          chains.push({ c: c, cyc: cyc });
        };
        for (i = 0; i < heads.length; i++) walk(heads[i]);
        for (i = 0; i < lns.length; i++) if (!seenN[lns[i]]) walk(lns[i]);
        out += '<div class="dr-sh">鏈結串列</div>';
        for (i = 0; i < chains.length; i++) {
          var ch = chains[i], h = '<div class="dr-scroll"><div class="dr-chain">';
          for (var j = 0; j < ch.c.length; j++) {
            var id = ch.c[j], e = H[id].e, lb = labHTML(lab, id), parts = [];
            for (var a = 0; a < e.a.length; a++) {
              var an = e.a[a][0];
              if (an === "next" || an === "prev" || an === "random" || !isScalar(e.a[a][1])) continue;
              parts.push(repr(e.a[a][1], 8));
            }
            var rnd = attr(e, "random"), dbl = attr(e, "prev") !== undefined;
            h += (j ? '<span class="dr-arw">' + (dbl ? "⇄" : "→") + "</span>" : "") +
              '<span class="dr-node' + (changed(id) ? " chg" : "") + (lab[id] ? " lab" : "") + '"><i>' + (lb || "&nbsp;") + "</i><b>" + esc(parts.join(":")) +
              "</b><small>#" + id + (rnd !== undefined ? " · r→" + (isRef(rnd) ? "#" + rnd.R : "None") : "") + "</small></span>";
          }
          var last = ch.c[ch.c.length - 1], lastNext = attr(H[last].e, "next");
          if (ch.cyc !== null) h += '<span class="dr-arw">→</span><span class="dr-null cyc">↺ #' + ch.cyc + "</span>";
          else if (!isRef(lastNext)) h += '<span class="dr-arw">→</span><span class="dr-null">None</span>';
          out += h + "</div></div>";
        }
      }
      if (objs.length) {
        out += '<div class="dr-sh">物件</div>';
        for (i = 0; i < objs.length; i++) if (!G.done[objs[i]]) out += '<div class="dr-ot">' + otree(objs[i], "", prevH, 0) + "</div>";
      }
      if (trees.length) {
        var tin = {};
        for (i = 0; i < trees.length; i++) {
          var e2 = H[trees[i]].e, L = attr(e2, "left"), R = attr(e2, "right");
          if (isRef(L)) tin[L.R] = 1; if (isRef(R)) tin[R.R] = 1;
        }
        out += '<div class="dr-sh">二元樹</div>';
        var done = {};
        for (i = 0; i < trees.length; i++) {
          if (tin[trees[i]] || done[trees[i]]) continue;
          out += treeSVG(trees[i], lab, changed, done);
        }
      }
      return out;
    }
    function treeSVG(root, lab, changed, done) {
      var pos = {}, x = 0, maxd = 0, edges = [];
      (function lay(n, dep) {
        if (done[n] || !H[n]) return;
        done[n] = 1;
        var e = H[n].e, L = attr(e, "left"), R = attr(e, "right");
        if (isRef(L) && H[L.R]) { edges.push([n, L.R]); lay(L.R, dep + 1); }
        pos[n] = [x++, dep]; if (dep > maxd) maxd = dep;
        if (isRef(R) && H[R.R]) { edges.push([n, R.R]); lay(R.R, dep + 1); }
      })(root, 0);
      var W = 40, HH = 58, w = x * W + 24, hh = (maxd + 1) * HH + 18;
      var s = '<div class="dr-scroll"><svg class="dr-tsvg" width="' + w + '" height="' + hh + '" viewBox="0 0 ' + w + " " + hh + '" role="img" aria-label="二元樹">';
      function cx(n) { return 12 + pos[n][0] * W + W / 2; }
      function cy(n) { return 26 + pos[n][1] * HH; }
      for (var i = 0; i < edges.length; i++) {
        if (!pos[edges[i][1]]) continue;
        s += '<line x1="' + cx(edges[i][0]) + '" y1="' + cy(edges[i][0]) + '" x2="' + cx(edges[i][1]) + '" y2="' + cy(edges[i][1]) + '"/>';
      }
      for (var n in pos) {
        var e = H[n].e, v = attr(e, "val"), lb = labHTML(lab, n), L = lab[n];
        var lvl = L ? (L.some ? (L.some(function (z) { return z.lvl === 1; }) ? 1 : 2) : 1) : 0;
        s += '<g class="tn' + (changed(n) ? " chg" : "") + (lvl === 1 ? " lab" : lvl === 2 ? " path" : "") + '"><circle cx="' + cx(n) + '" cy="' + cy(n) + '" r="15"/>' +
          '<text x="' + cx(n) + '" y="' + (cy(n) + 4.5) + '" text-anchor="middle">' + esc(repr(v, 4)) + "</text>" +
          (lb && lvl === 1 ? '<text class="tl" x="' + cx(n) + '" y="' + (cy(n) - 19) + '" text-anchor="middle">' + lb + "</text>" : "") + "</g>";
      }
      return s + "</svg></div>";
    }

    /* ---------- 繪製 ---------- */
    function argsText(fr) {
      var p = [];
      for (var i = 0; i < fr.args.length; i++) {
        var v = fr.vars[fr.args[i]];
        if (v !== undefined) p.push(fr.args[i] + "=" + repr(v, 18));
      }
      return fr.name + "(" + p.join(", ") + ")";
    }
    function frameHTML(fr, pf, ctx, isTop) {
      var h = "";
      for (var i = 0; i < fr.order.length; i++) {
        var nm = fr.order[i], v = fr.vars[nm], pv = pf ? pf.vars[nm] : undefined;
        var ch = pf && J(pv) !== J(v);
        var c2 = { top: ctx.top, fr: fr, all: ctx.all, prevH: ctx.prevH };
        h += '<div class="dr-v' + (ch ? " chg" : "") + (pf && pv === undefined ? " new" : "") + '"><span class="dr-vn">' + esc(nm) +
          '</span><div class="dr-vv">' + valHTML(nm, v, pv, c2) + "</div></div>";
      }
      if (!fr.order.length) h = '<div class="dr-none">（尚無區域變數）</div>';
      return h;
    }
    function stateHTML(st, pst) {
      var fs = frames(st), pfs = pst ? frames(pst) : [], pmap = {}, i;
      for (i = 0; i < pfs.length; i++) pmap[pfs[i].fid] = pfs[i];
      H = heapOf(st);
      var prevH = pst ? heapOf(pst) : null;
      var curH = H;
      var top = fs[fs.length - 1], ctx = { top: top, all: fs, prevH: prevH };
      prepObjs(fs);
      var h = "";
      if (!fs.length) h += '<div class="dr-none">函式已返回，呼叫堆疊為空。</div>';
      if (fs.length > 1) h += '<div class="dr-sh">呼叫堆疊（深度 ' + fs.length + "，最上層為目前執行）</div>";
      var topH = "";
      if (top) {  // 先畫最上層（目前執行的呼叫框），讓共享物件在這裡完整展開
        var tpf = pmap[top.fid];
        topH = '<div class="dr-fr top' + (pst && !tpf ? " enter" : "") + '"><div class="dr-fh"><code>' + esc(argsText(top)) + "</code>" +
          (pst && !tpf ? '<span class="dr-badge">新呼叫</span>' : "") + "</div>" + frameHTML(top, tpf, ctx, true) + "</div>";
      }
      for (i = 0; i < fs.length - 1; i++) {
        var fr = fs[i], pf = pmap[fr.fid];
        h += '<details class="dr-fr low" data-fid="' + fr.fid + '"' + (openF[fr.fid] ? " open" : "") + '><summary><code>' + esc(argsText(fr)) + "</code></summary>" + frameHTML(fr, pf, ctx, false) + "</details>";
      }
      h += topH;
      H = curH;
      h += structHTML(fs, prevH);
      return h;
    }
    function changes(st, pst) {
      var out = [];
      if (!pst) return out;
      var fs = frames(st), pfs = frames(pst), pmap = {}, i, j;
      for (i = 0; i < pfs.length; i++) pmap[pfs[i].fid] = pfs[i];
      H = heapOf(st);
      for (i = 0; i < fs.length; i++) {
        var pf = pmap[fs[i].fid];
        if (!pf) continue;
        for (j = 0; j < fs[i].order.length; j++) diff(fs[i].order[j], pf.vars[fs[i].order[j]], fs[i].vars[fs[i].order[j]], out);
      }
      var ph = heapOf(pst), cur = H;
      for (var n in cur) {
        if (ph[n] && ph[n].id !== cur[n].id) {
          var a = ph[n].e, b = cur[n].e;
          for (j = 0; j < b.a.length; j++) {
            var pa = attr(a, b.a[j][0]);
            if (J(pa) !== J(b.a[j][1])) {
              H = ph; var nmA = refLabel(+n); H = cur;
              diff(nmA.replace(/\(.*\)$/, "") + "." + b.a[j][0], pa, b.a[j][1], out);
            }
          }
        }
      }
      if (out.length > 8) out = out.slice(0, 8).concat(["…"]);
      return out;
    }

    function setLine(cls, l) {
      var old = sec.querySelectorAll(".ln." + cls);
      for (var i = 0; i < old.length; i++) old[i].classList.remove(cls);
      if (l && lineEls[l]) lineEls[l].classList.add(cls);
    }
    function scrollCode(l) {
      var el = lineEls[l]; if (!el) return;
      var top = el.offsetTop, hgt = codeW.clientHeight;
      if (top < codeW.scrollTop + 8 || top + el.offsetHeight > codeW.scrollTop + hgt - 8) codeW.scrollTop = Math.max(0, top - hgt / 3);
    }

    function render() {
      var st = pos ? S[pos - 1] : null, pst = pos > 1 ? S[pos - 2] : null;
      H = st ? heapOf(st) : {};
      setLine("cur", st ? st.l : 0);
      var nxt = asking ? S[asking - 1].l : (pos < N ? S[pos].l : 0);
      setLine("nx", nxt && (!st || nxt !== st.l || asking) ? nxt : 0);
      if (st) scrollCode(st.l); else if (nxt) scrollCode(nxt);
      posEl.textContent = pos ? pos + " / " + N : "開始 / " + N;
      range.value = asking ? asking - 1 : pos;
      var h = "";
      if (!st) {
        h += '<div class="dr-hd"><b>準備開始</b></div><p>共 <b>' + N + '</b> 步，每一步都是 Python 實際執行的結果。按「下一步」或鍵盤 → 逐步前進，← 後退，空白鍵自動播放。' +
          '程式碼中<span class="dr-lg cur">藍色</span>是剛執行完的行，<span class="dr-lg nx">橘色箭頭</span>是下一行；變數旁的<span class="dr-lg chg">黃色</span>標示這一步改變的值。</p>';
        if (data.intro) h += "<p>" + md(data.intro) + "</p>";
        if (keySteps.length) h += '<p class="dr-tip">◆ 標記的是決策、不變量、剪枝與易錯等關鍵步驟；開啟「預測模式」時，遇到 ❓ 步驟會先請你預測結果。</p>';
      } else {
        var fs = frames(st), dep = fs.length;
        h += '<div class="dr-hd"><b>步驟 ' + pos + '</b><span>第 ' + st.l + " 行" + (dep > 1 ? "・遞迴/呼叫深度 " + dep : "") + "</span>" +
          (st.e === "ret" ? '<span class="dr-badge">返回</span>' : st.e === "call" ? '<span class="dr-badge call">呼叫</span>' : st.e === "done" ? '<span class="dr-badge">呼叫已返回</span>' : "") + "</div>";
        h += '<div class="dr-line"><code>' + esc(lineText(st.l)) + "</code></div>";
        if (st.q && answers[pos] !== undefined) {
          var ok = answers[pos] === st.q.a, skip = answers[pos] < 0;
          h += '<div class="dr-fb ' + (skip ? "" : ok ? "ok" : "bad") + '">' + (skip ? "答案：「" + esc(st.q.o[st.q.a]) + "」" : ok ? "✓ 預測正確：" + esc(st.q.o[st.q.a]) : "✗ 你選了「" + esc(st.q.o[answers[pos]]) + "」，實際是「" + esc(st.q.o[st.q.a]) + "」") +
            (st.q.w ? '<div class="dr-why">' + md(st.q.w) + "</div>" : "") + "</div>";
        }
        var notes = st.n || [], plain = false;
        if (st.e === "call") { h += '<p class="dr-nar dr-callto">→ 進入 <code>' + esc(argsText(fs[fs.length - 1])) + "</code></p>"; plain = true; }
        else if (st.e === "done" && !(st.n || []).length) { h += '<p class="dr-nar">第 ' + st.l + " 行呼叫的函式已返回，這一行執行完成。</p>"; plain = true; }
        for (var i = 0; i < notes.length; i++) {
          if (!notes[i][0]) { h += '<p class="dr-nar">' + md(notes[i][1]) + "</p>"; plain = true; }
        }
        for (i = 0; i < notes.length; i++) {
          if (notes[i][0]) h += '<div class="dr-note k-' + notes[i][0] + '"><span class="dr-k k-' + notes[i][0] + '">' + esc(KIND[notes[i][0]]) + "</span>" + md(notes[i][1]) + "</div>";
        }
        if (st.r !== undefined) h += '<div class="dr-ret">↩ 回傳 <code>' + esc(repr(P[st.r], 200)) + "</code></div>";
        var ch = changes(st, pst);
        if (ch.length) {
          h += '<div class="dr-chg"><span>變更</span>';
          for (i = 0; i < ch.length; i++) h += "<code>" + esc(ch[i]) + "</code>";
          h += "</div>";
        } else if (!plain && st.r === undefined) h += '<div class="dr-chg"><span>變更</span><em>（無：這一步只做判斷或跳轉）</em></div>';
        if (pos === N) {
          h += '<div class="dr-end"><b>■ 執行結束</b>，輸出 <code>' + esc(data.result) + '</code>。<button type="button" class="dr-tosum">看本題關鍵洞察 ↓</button></div>';
        }
      }
      if (asking) {
        var aq = S[asking - 1].q;
        h = '<div class="dr-hd"><b>❓ 先預測</b><span>步驟 ' + asking + "・第 " + S[asking - 1].l + " 行</span></div>" +
          '<div class="dr-line"><code>' + esc(lineText(S[asking - 1].l)) + "</code></div>" +
          '<div class="dr-ask"><p>' + md(aq.q) + '</p><div class="dr-opts">';
        for (var o = 0; o < aq.o.length; o++) h += '<button type="button" data-o="' + o + '">' + esc(aq.o[o]) + "</button>";
        h += '</div><button type="button" class="dr-skip" data-o="-1">略過，直接看答案</button></div>';
      }
      sayEl.innerHTML = h;
      stEl.innerHTML = st ? stateHTML(st, pst) : '<div class="dr-none">尚未執行。</div>';
      if (asking) {
        var b0 = sayEl.querySelector(".dr-opts button");
        if (b0 && sec.contains(d.activeElement)) b0.focus({ preventScroll: true });
      }
      var bs = bar.querySelectorAll("button");
      for (var b = 0; b < bs.length; b++) {
        var act = bs[b].getAttribute("data-a");
        bs[b].disabled = (act === "first" || act === "prev") ? (pos === 0 && !asking) : (act === "next" || act === "last") ? (pos === N) : false;
      }
      sum.classList.toggle("hl", pos === N);
    }

    function go(k, stepping) {
      k = Math.max(0, Math.min(N, k));
      asking = 0;
      if (stepping && k === pos + 1 && pred.checked && S[k - 1].q && answers[k] === undefined) {
        asking = k; stop(); render(); return;
      }
      pos = k; render();
    }
    function stop() {
      if (timer) { clearTimeout(timer); timer = null; }
      playBtn.innerHTML = ICON.play + "<span>播放</span>";
      playBtn.setAttribute("aria-label", "自動播放");
      playBtn.classList.remove("on");
    }
    function tick() {
      timer = setTimeout(function () {
        if (pos >= N) { stop(); return; }
        go(pos + 1, true);
        if (asking || pos >= N) { stop(); return; }
        tick();
      }, +speed.value);
    }
    function play() {
      if (timer) { stop(); return; }
      if (pos >= N) go(0);
      playBtn.innerHTML = ICON.pause + "<span>暫停</span>";
      playBtn.setAttribute("aria-label", "暫停");
      playBtn.classList.add("on");
      go(pos + 1, true);
      if (asking || pos >= N) { stop(); return; }
      tick();
    }
    function act(a) {
      if (a === "play") { play(); return; }
      stop();
      if (a === "first") go(0);
      else if (a === "prev") { if (asking) { asking = 0; render(); } else go(pos - 1); }
      else if (a === "next") { if (asking) return; go(pos + 1, true); }
      else if (a === "last") go(N);
      else if (a === "nk" || a === "pk") {
        var cur = asking ? asking - 1 : pos, t = null;
        for (var i = 0; i < keySteps.length; i++) {
          if (a === "nk" && keySteps[i] > cur) { t = keySteps[i]; break; }
          if (a === "pk" && keySteps[i] < cur) t = keySteps[i];
        }
        if (t !== null) go(t);
      }
    }
    sec.addEventListener("click", function (e) {
      var b = e.target.closest ? e.target.closest("button") : null;
      if (!b || !sec.contains(b)) return;
      if (b.classList.contains("dr-tosum")) { sum.scrollIntoView({ behavior: "smooth", block: "center" }); return; }
      var o = b.getAttribute("data-o");
      if (o !== null && asking) { var k2 = asking; answers[k2] = +o; asking = 0; pos = k2; render(); return; }
      var a = b.getAttribute("data-a");
      if (a) act(a);
    });
    sec.addEventListener("toggle", function (e) {
      var t = e.target;
      if (t.classList && t.classList.contains("low")) openF[t.getAttribute("data-fid")] = t.open;
    }, true);
    range.addEventListener("input", function () { stop(); go(+range.value); });
    sec.addEventListener("keydown", function (e) {
      var tg = e.target.tagName;
      if (tg === "SELECT" || (tg === "INPUT" && e.target.type === "range")) return;
      var k = e.key;
      if (k === "ArrowRight") { e.preventDefault(); act("next"); }
      else if (k === "ArrowLeft") { e.preventDefault(); act("prev"); }
      else if (k === "Home") { e.preventDefault(); act("first"); }
      else if (k === "End") { e.preventDefault(); act("last"); }
      else if ((k === " " || k === "Spacebar") && tg !== "BUTTON" && tg !== "INPUT" && tg !== "SUMMARY") { e.preventDefault(); act("play"); }
    });
    if (!sec.hasAttribute("tabindex")) sec.setAttribute("tabindex", "-1");
    render();
  }
})();
