#!/usr/bin/env python3
"""版型與離線功能檢查（Playwright）。

1. 靜態檢查（全部頁面）：相對連結與錨點存在、無外部資源（http/https 的 src、link、@import、url()）。
2. 瀏覽器檢查：手機 320/375/390/430、桌機 1280/1440/1920 CSS px，
   以 file:// 開啟，檢查整頁水平溢出、主要元素是否超出視窗、主控台錯誤、
   JS 停用時內容完整（複製按鈕維持隱藏、程式碼仍可見），以及複製按鈕可用。
用法：python3 tools/check_layout.py [--engines chromium,webkit] [--shots DIR] [題號 ...]
"""
import re
import sys
import json
import html
from pathlib import Path
from urllib.parse import urlparse, unquote

from common import SITE, load_meta, load_progress, save_progress

MOBILE = [320, 375, 390, 430]
DESKTOP = [1280, 1440, 1920]


def static_check(files):
    errs = {}
    for f in files:
        t = f.read_text(encoding="utf-8")
        e = []
        if re.search(r'<(?:script|img|link|iframe)[^>]+(?:src|href)="(?:https?:)?//', t):
            e.append("外部資源")
        if re.search(r"@import|url\((?!#)", t):
            e.append("CSS 外部參照")
        ids = set(re.findall(r'\sid="([^"]+)"', t))
        for href in re.findall(r'<a [^>]*href="([^"]+)"', t):
            href = html.unescape(href)
            u = urlparse(href)
            if u.scheme in ("http", "https", "mailto"):
                continue
            if href.startswith("#"):
                if unquote(href[1:]) not in ids:
                    e.append(f"錨點不存在 {href}")
                continue
            target = (f.parent / unquote(u.path)).resolve()
            if not target.exists():
                e.append(f"連結失效 {href}")
            elif u.fragment and target.suffix == ".html":
                tt = target.read_text(encoding="utf-8")
                if f'id="{unquote(u.fragment)}"' not in tt:
                    e.append(f"錨點不存在 {href}")
        if e:
            errs[str(f.relative_to(SITE))] = sorted(set(e))
    return errs


OVERFLOW_JS = """() => {
  const vw = document.documentElement.clientWidth;
  const bad = [];
  const ok = el => el.closest('pre, .tw, .catnav, .crumbs, .svgfig, .dr-scroll, .dr-codew');
  for (const el of document.querySelectorAll('body *')) {
    if (ok(el) || el.closest('.skip')) continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 && r.height === 0) continue;
    if (getComputedStyle(el).display === 'none') continue;
    if (r.right > vw + 1 || r.left < -1) bad.push(el.tagName + '.' + el.className + ' [' + Math.round(r.left) + ',' + Math.round(r.right) + ']');
    if (bad.length > 5) break;
  }
  return {sw: document.documentElement.scrollWidth, vw, bad,
          minFont: Math.min(...[...document.querySelectorAll('.prose p, .prose li, pre')].slice(0,200).map(e => parseFloat(getComputedStyle(e).fontSize)))};
}"""


def browser_check(pages, engines, shots):
    from playwright.sync_api import sync_playwright
    results = {}
    with sync_playwright() as pw:
        for eng in engines:
            try:
                browser = getattr(pw, eng).launch()
            except Exception as ex:  # 引擎未安裝
                results[f"engine:{eng}"] = [f"無法啟動：{str(ex).splitlines()[0]}"]
                continue
            for w in MOBILE + DESKTOP:
                mobile = w in MOBILE
                ctx_kw = dict(viewport={"width": w, "height": 844 if mobile else 900},
                              device_scale_factor=3 if mobile and eng != "firefox" else 1)
                if mobile and eng != "firefox":
                    ctx_kw.update(is_mobile=True, has_touch=True)
                for js in (True, False):
                    if not js and w not in (375, 1440):
                        continue
                    ctx = browser.new_context(java_script_enabled=js, **ctx_kw)
                    if js and eng == "chromium":
                        ctx.grant_permissions(["clipboard-read", "clipboard-write"])
                    page = ctx.new_page()
                    errors = []
                    page.on("pageerror", lambda e: errors.append(str(e)))
                    page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
                    page.on("request", lambda r: errors.append("外部請求 " + r.url) if r.url.startswith("http") else None)
                    for f in pages:
                        key = f"{eng}/{w}/{'js' if js else 'nojs'}/{f.relative_to(SITE)}"
                        errors.clear()
                        page.goto(f.as_uri())
                        page.wait_for_load_state("load")
                        info = page.evaluate(OVERFLOW_JS)
                        e = []
                        if info["sw"] > info["vw"] + 1:
                            e.append(f"整頁水平溢出 {info['sw']}>{info['vw']}")
                        if info["bad"]:
                            e.append("元素超出視窗 " + "; ".join(info["bad"][:3]))
                        if info["minFont"] < 12:
                            e.append(f"字級過小 {info['minFont']}")
                        if f.name != "index.html":
                            vis_copy = page.locator("button.copy:visible").count()
                            codes = page.locator("figure.code pre code").count()
                            if js and codes and vis_copy != codes:
                                e.append(f"複製按鈕 {vis_copy}/{codes}")
                            if not js and vis_copy:
                                e.append("JS 停用時不應顯示複製按鈕")
                            if not page.locator("article.prose h2").count():
                                e.append("內文未呈現")
                            # 互動 Dry Run：JS 啟用時可逐步執行；停用時顯示靜態關鍵步驟
                            if js:
                                if page.locator("section.dr.on .dr-bar:visible").count() != page.locator("section.dr").count():
                                    e.append("Dry Run 控制列未啟用")
                                else:
                                    for _ in range(3):
                                        ask = page.locator("section.dr").first.locator(".dr-opts button")
                                        (ask.first if ask.count() else page.locator("section.dr").first.locator(".dr-nextb")).click()
                                    if not page.locator("section.dr").first.locator(".ln.cur").count():
                                        e.append("Dry Run 未標亮目前執行行")
                                    if not page.locator("section.dr").first.locator(".dr-say").inner_text().strip():
                                        e.append("Dry Run 說明為空")
                            elif page.locator("section.dr .dr-static:visible").count() != page.locator("section.dr").count() or page.locator("section.dr .dr-bar:visible").count():
                                e.append("JS 停用時 Dry Run 應顯示靜態摘要")
                            if js and eng == "chromium" and codes and w == 390:
                                page.locator("button.copy").first.click()
                                page.wait_for_timeout(150)
                                txt = page.locator("button.copy").first.inner_text()
                                if txt not in ("已複製", "已選取，請手動複製"):
                                    e.append(f"複製按鈕回饋異常：{txt}")
                                clip = page.evaluate("navigator.clipboard.readText()")
                                first = page.locator("figure.code pre code").first.text_content()
                                if clip.strip() != first.strip():
                                    e.append("剪貼簿內容與程式碼不符")
                        e += [f"主控台/請求錯誤：{x}" for x in errors]
                        if e:
                            results[key] = e
                        if shots and js and w in (375, 1440):
                            out = Path(shots) / f"{eng}-{w}-{f.stem}.png"
                            out.parent.mkdir(parents=True, exist_ok=True)
                            page.screenshot(path=str(out), full_page=False)
                    ctx.close()
            browser.close()
    return results


def main(argv):
    engines = ["chromium"]
    shots = None
    ids = []
    it = iter(argv)
    for a in it:
        if a == "--engines":
            engines = next(it).split(",")
        elif a == "--shots":
            shots = next(it)
        else:
            ids.append(a)
    _, probs = load_meta()
    all_pages = [SITE / "index.html"] + [SITE / p["folder"] / p["file"] for p in probs
                                         if (SITE / p["folder"] / p["file"]).exists()]
    s_errs = static_check(all_pages)
    pages = all_pages if not ids else [SITE / "index.html"] + [SITE / p["folder"] / p["file"] for p in probs if p["id"] in ids]
    b_errs = browser_check(pages, engines, shots)
    prog = load_progress()
    for p in probs:
        f = SITE / p["folder"] / p["file"]
        if f in pages and f.exists():
            rel = str(f.relative_to(SITE))
            bad = rel in s_errs or any(k.endswith("/" + rel) for k in b_errs if not k.startswith("engine:"))
            prog["problems"].setdefault(p["id"], {})["layout"] = "fail" if bad else "ok"
            prog["problems"][p["id"]]["layout_engines"] = [e for e in engines if f"engine:{e}" not in b_errs]
    s = save_progress(prog)
    print(json.dumps({"static": s_errs, "browser": b_errs}, ensure_ascii=False, indent=1)[:6000])
    print(f"checked {len(pages)} pages × {len(MOBILE + DESKTOP)} widths × {engines}; summary={s}")
    real = {k: v for k, v in b_errs.items() if not k.startswith("engine:")}
    return 1 if (s_errs or real) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
