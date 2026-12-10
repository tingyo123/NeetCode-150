#!/usr/bin/env python3
"""互動 Dry Run 的完整瀏覽器檢查（Playwright / Chromium）。

對每一題的頁面，在手機（320、375 px，觸控）與桌機（1280 px）尺寸下：
1. 以進度條逐一跳到每一步，確認沒有主控台錯誤、沒有整頁水平溢出、
   元件內的元素沒有超出視窗（可捲動容器除外），且每一步都標亮了程式碼行；
2. 從頭以「下一步」走完全程，遇到預測題就作答，確認預測流程與自動前進可用；
3. 確認頁面顯示的步數與嵌入資料一致，最後一步顯示的輸出與資料中的結果一致。

用法：python3 tools/check_dryrun.py [題號 ...]
"""
import json
import os
import sys

from common import SITE, load_meta

os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")

SWEEP_JS = """(idx) => {
  const sec = document.querySelectorAll('section.dr')[idx];
  const data = JSON.parse(sec.querySelector('.dr-data').textContent);
  const range = sec.querySelector('input[type=range]');
  const vw = document.documentElement.clientWidth;
  const errs = [];
  const n = data.steps.length;
  if (+range.max !== n) errs.push('進度條最大值 ' + range.max + ' ≠ 步數 ' + n);
  for (let k = 0; k <= n; k++) {
    range.value = k;
    range.dispatchEvent(new Event('input', {bubbles: true}));
    if (document.documentElement.scrollWidth > vw + 1) { errs.push('步驟 ' + k + '：整頁水平溢出 ' + document.documentElement.scrollWidth); break; }
    if (k > 0) {
      const cur = sec.querySelector('.ln.cur');
      if (!cur || +cur.dataset.l !== data.steps[k - 1].l) { errs.push('步驟 ' + k + '：標亮行與資料不符'); break; }
      if (!sec.querySelector('.dr-say').textContent.trim()) { errs.push('步驟 ' + k + '：說明為空'); break; }
    }
    for (const el of sec.querySelectorAll('.dr-side *')) {
      if (el.closest('.dr-scroll, pre')) continue;
      const r = el.getBoundingClientRect();
      if (r.width === 0 && r.height === 0) continue;
      if (r.right > vw + 1) { errs.push('步驟 ' + k + '：元素超出視窗 ' + el.tagName + '.' + el.className + ' right=' + Math.round(r.right)); break; }
    }
    if (errs.length) break;
  }
  const endText = sec.querySelector('.dr-say').textContent;
  if (!endText.includes(data.result)) errs.push('最後一步未顯示輸出 ' + data.result);
  return {errs, n};
}"""


RESET_JS = """(idx) => { const r = document.querySelectorAll('section.dr')[idx].querySelector('input[type=range]');
  r.value = 0; r.dispatchEvent(new Event('input', {bubbles: true})); }"""


def walk_with_predictions(page, idx, n):
    """從頭按「下一步」走完全程；預測題一律選第一個選項。回傳 (按鍵次數, 預測題數, 最後位置)。"""
    sec = page.locator("section.dr").nth(idx)
    page.evaluate(RESET_JS, idx)  # 窄螢幕會隱藏「回到開頭」按鈕，改用進度條
    asks = clicks = 0
    for _ in range(n * 2 + 5):
        opt = sec.locator(".dr-opts button")
        if opt.count():
            opt.first.click()
            asks += 1
        else:
            nxt = sec.locator(".dr-nextb")
            if nxt.is_disabled():
                break
            nxt.click()
        clicks += 1
    pos = sec.locator(".dr-pos").inner_text()
    return clicks, asks, pos


def main(argv):
    from playwright.sync_api import sync_playwright
    _, probs = load_meta()
    targets = [p for p in probs if not argv or p["id"] in argv]
    bad = {}
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w, mobile in ((320, True), (375, True), (1280, False)):
            ctx = browser.new_context(viewport={"width": w, "height": 812 if mobile else 900},
                                      device_scale_factor=2 if mobile else 1, is_mobile=mobile, has_touch=mobile)
            page = ctx.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            for p in targets:
                f = SITE / p["folder"] / p["file"]
                errors.clear()
                page.goto(f.as_uri())
                e = []
                nsec = page.locator("section.dr").count()
                if not nsec or page.locator("section.dr.on").count() != nsec:
                    e.append("Dry Run 未啟用")
                for idx in range(nsec if not e else 0):
                    tag = f"[第 {idx + 1} 個] " if nsec > 1 else ""
                    sec = page.locator("section.dr").nth(idx)
                    res = page.evaluate(SWEEP_JS, idx)
                    e += [tag + x for x in res["errs"]]
                    if w == 375:
                        clicks, asks, pos = walk_with_predictions(page, idx, res["n"])
                        if pos != f"{res['n']} / {res['n']}":
                            e.append(f"{tag}逐步走完後位置為 {pos}")
                        if asks == 0:
                            e.append(f"{tag}逐步走完沒有遇到任何預測題")
                    # 自動播放：4× 速度播放約 1 秒，位置必須前進
                    page.evaluate(RESET_JS, idx)
                    sec.locator("select").select_option("220")
                    sec.locator(".dr-play").click()
                    page.wait_for_timeout(900)
                    sec.locator(".dr-play").click() if "on" in (sec.locator(".dr-play").get_attribute("class") or "") else None
                    pos = sec.locator(".dr-pos").inner_text()
                    if pos.startswith("開始") and not sec.locator(".dr-ask").count():
                        e.append(f"{tag}自動播放沒有前進")
                e += [f"主控台錯誤：{x}" for x in errors]
                if e:
                    bad[f"{w}/{p['id']}"] = e
                print(("✗ " if e else "✓ ") + f"{w}px {p['id']} {p['slug']}" + ("" if not e else "\n    " + "\n    ".join(e)))
            ctx.close()
        browser.close()
    print(json.dumps({"failed": len(bad)}, ensure_ascii=False))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
