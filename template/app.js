/* 漸進式增強：沒有 JavaScript 時頁面仍完整可讀；此腳本只加上複製按鈕、目錄高亮與索引篩選 */
(function () {
  "use strict";
  var d = document;

  function fallbackCopy(text) {
    var ta = d.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.cssText = "position:fixed;top:0;left:0;opacity:0;font-size:16px";
    d.body.appendChild(ta);
    ta.select();
    ta.setSelectionRange(0, text.length);
    var ok = false;
    try { ok = d.execCommand("copy"); } catch (e) { ok = false; }
    d.body.removeChild(ta);
    return ok;
  }
  function selectNode(node) {
    try {
      var r = d.createRange(); r.selectNodeContents(node);
      var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
    } catch (e) {}
  }
  function flash(btn, msg, cls) {
    var old = btn.getAttribute("data-label") || btn.textContent;
    btn.setAttribute("data-label", old);
    btn.textContent = msg;
    if (cls) btn.classList.add(cls);
    setTimeout(function () { btn.textContent = old; btn.classList.remove("done"); }, 1800);
  }
  var btns = d.querySelectorAll("button.copy");
  for (var i = 0; i < btns.length; i++) {
    (function (btn) {
      btn.hidden = false;
      btn.addEventListener("click", function () {
        var code = btn.closest(".code").querySelector("pre code");
        var text = code.textContent;
        var done = function () { flash(btn, "已複製", "done"); };
        var fail = function () {
          if (fallbackCopy(text)) { done(); return; }
          selectNode(code);
          flash(btn, "已選取，請手動複製");
        };
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(text).then(done, fail);
        } else { fail(); }
      });
    })(btns[i]);
  }

  /* 側欄目錄：標示目前閱讀章節 */
  var links = d.querySelectorAll(".sidebar .toc a");
  if (links.length && "IntersectionObserver" in window) {
    var map = {}, heads = [];
    for (var j = 0; j < links.length; j++) {
      var id = decodeURIComponent(links[j].getAttribute("href").slice(1));
      var h = d.getElementById(id);
      if (h) { map[id] = links[j]; heads.push(h); }
    }
    var current = null;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) {
          if (current) current.classList.remove("on");
          current = map[e.target.id]; if (current) current.classList.add("on");
        }
      });
    }, { rootMargin: "-60px 0px -70% 0px" });
    heads.forEach(function (h) { io.observe(h); });
  }

  /* 行動版目錄：點選後自動收合 */
  var tm = d.querySelector(".toc-m");
  if (tm) tm.addEventListener("click", function (e) { if (e.target.tagName === "A") tm.open = false; });

  /* 索引頁篩選 */
  var box = d.querySelector(".filter");
  if (box) {
    box.hidden = false;
    var inp = box.querySelector("input");
    var items = d.querySelectorAll(".plist li");
    var cats = d.querySelectorAll(".cat");
    inp.addEventListener("input", function () {
      var q = inp.value.trim().toLowerCase();
      for (var k = 0; k < items.length; k++) {
        var t = items[k].getAttribute("data-s");
        items[k].style.display = !q || t.indexOf(q) >= 0 ? "" : "none";
      }
      for (var c = 0; c < cats.length; c++) {
        var vis = cats[c].querySelectorAll('.plist li:not([style*="none"])').length;
        cats[c].style.display = vis ? "" : "none";
      }
    });
  }
})();
