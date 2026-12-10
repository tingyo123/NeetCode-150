#!/usr/bin/env python3
"""由 content/*.md + template/ 生成 site/ 下的 standalone HTML。

用法：python3 tools/build.py            # 建置全部已有內容的題目與 index.html
      python3 tools/build.py 0001 0049  # 只建置指定題號（index 仍會重建）
"""
import html
import re
import sys
import datetime

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from common import (SITE, TEMPLATE, REQUIRED_SECTIONS, load_meta, content_path, parse_front,
                    fences, load_progress, save_progress)
import dryrun

BUILT = datetime.date.today().isoformat()
FMT = HtmlFormatter(nowrap=True)
LEXER = PythonLexer()


def pyg_css():
    light = HtmlFormatter(style="default").get_style_defs(".hl")
    dark = HtmlFormatter(style="github-dark").get_style_defs(".hl")
    keep = lambda css: "\n".join(l for l in css.splitlines()
                                 if l.startswith(".hl .") and "background" not in l.split("{")[1][:40]
                                 or l.startswith(".hl .") and "border" in l)
    return keep(light) + "\n@media (prefers-color-scheme:dark){\n" + keep(dark) + "\n}\n"


CSS = (TEMPLATE / "style.css").read_text(encoding="utf-8") + "\n/* Pygments */\n" + pyg_css()
JS = (TEMPLATE / "app.js").read_text(encoding="utf-8")
PAGE_CSS = CSS + (TEMPLATE / "dryrun.css").read_text(encoding="utf-8")
PAGE_JS = JS + "\n" + (TEMPLATE / "dryrun.js").read_text(encoding="utf-8")
PAGE_T = (TEMPLATE / "page.html").read_text(encoding="utf-8")
INDEX_T = (TEMPLATE / "index.html").read_text(encoding="utf-8")


def fill(t, **kw):
    return re.sub(r"\{\{(\w+)\}\}", lambda m: str(kw[m.group(1)]), t)


def code_html(lang, flags, attrs, code):
    title = attrs.get("title", "")
    if lang in ("python", "py"):
        inner = highlight(code, LEXER, FMT).rstrip("\n")
        cls, label = "code", "python"
    else:
        inner = html.escape(code)
        cls, label = "code plain" + (" diagram" if lang in ("diagram", "text") else ""), (lang or "text")
    badge = '<span class="ok" title="已通過本地測資">✓ 已測試</span>' if "solution" in flags else ""
    return (f'<figure class="{cls}"><div class="cap"><span class="lang">{html.escape(label)}</span>'
            f'<span class="t">{html.escape(title)}</span>{badge}'
            f'<button class="copy" type="button" hidden>複製</button></div>'
            f'<pre><code class="hl">{inner}\n</code></pre></figure>')


def toc_html(tokens):
    if not tokens:
        return ""
    out = ["<ol>"]
    for t in tokens:
        out.append(f'<li><a href="#{t["id"]}">{t["name"]}</a>{toc_html(t["children"])}</li>')
    out.append("</ol>")
    return "".join(out)


def render(md_text, probs_by_id, here, dry=None):
    meta, body = parse_front(md_text)
    blocks = {}
    if dry:  # [(插入位置, HTML, 解法標題)]；同一位置依序排列
        multi = len(dry) > 1
        items = sorted(enumerate(dry), key=lambda x: x[1][0])
        for i, (pos, dry_html, title) in reversed(items):
            if not dry_html:
                continue
            head = f"互動 Dry Run：{title}" if multi else "互動 Dry Run"
            key = f"XDRYRUN{i}X"
            body = body[:pos].rstrip("\n") + f"\n\n### {head}\n\n{key}\n\n" + body[pos:].lstrip("\n")
            blocks[key] = dry_html

    def repl(m):
        lang, flags, attrs, code = fences_one(m)
        if flags & {"test", "setup"}:
            return ""
        key = f"XCODEBLOCK{len(blocks)}X"
        blocks[key] = code_html(lang, flags, attrs, code)
        return f"\n\n{key}\n\n"

    def fences_one(m):
        f = fences(m.group(0))[0]
        return f[0], f[1], f[2], f[3]

    body = re.sub(r"^```([^\n`]*)\n(.*?)\n```[ \t]*$", repl, body, flags=re.S | re.M)

    missing = []

    def xlink(m):
        pid, label = m.group(1), m.group(2)
        q = probs_by_id.get(pid)
        if not q:
            missing.append(pid)
            return label or pid
        text = label or f"{int(q['id'])}. {q['title']}"
        if not content_path(q).exists():
            return f"{text}（尚未收錄）"
        href = (q["file"] if q["folder"] == here["folder"] else f"../{q['folder']}/{q['file']}")
        return f"[{text}]({href})"

    body = re.sub(r"\[\[(\d{4})(?:\|([^\]]+))?\]\]", xlink, body)

    counter = {"n": 0}

    def slug(value, sep):
        counter["n"] += 1
        return f"s{counter['n']}"

    md = markdown.Markdown(extensions=["tables", "attr_list", "sane_lists", "md_in_html",
                                       "toc"],
                           extension_configs={"toc": {"slugify": slug, "toc_depth": "2-3"}})
    out = md.convert(body)
    for k, v in blocks.items():
        out = out.replace(f"<p>{k}</p>", v)
    out = out.replace("<table>", '<div class="tw"><table>').replace("</table>", "</table></div>")
    out = re.sub(r"<blockquote>\s*<p>\[!(tip|warn|key|note)\]\s*",
                 lambda m: f'<blockquote class="{m.group(1)}">\n<p>', out)
    leftover = re.findall(r"XCODEBLOCK\d+X", out)
    return meta, out, toc_html(md.toc_tokens), missing + leftover


def lint(md_text, p):
    issues = []
    meta, body = parse_front(md_text)
    if "[[" in str(meta.get("summary", "")) or not meta.get("summary"):
        issues.append("summary 缺少或含未處理的交叉連結")
    fs = fences(body)
    for sec in REQUIRED_SECTIONS:
        if not re.search(rf"^## .*{sec}", body, re.M):
            issues.append(f"缺少章節：{sec}")
    if not any("solution" in f[1] for f in fs):
        issues.append("沒有標記 solution 的完整解法")
    if re.search(r"^(?:>|[ \t]+)[ \t>]*```", body, re.M):
        issues.append("程式碼區塊位於引用或縮排內，無法正確渲染")
    if not any("test" in f[1] for f in fs):
        issues.append("沒有測試區塊")
    return issues


def catlist_html(cat_probs, cur, here_folder):
    items = []
    for q in cat_probs:
        href = q["file"] if q["folder"] == here_folder else f"../{q['folder']}/{q['file']}"
        label = f'<span class="n">{int(q["id"])}</span><span>{html.escape(q["title"])}</span>'
        if not content_path(q).exists():
            items.append(f'<li><a class="na" aria-disabled="true">{label}</a></li>')
        elif q is cur:
            items.append(f'<li><a href="{href}" aria-current="page">{label}</a></li>')
        else:
            items.append(f'<li><a href="{href}">{label}</a></li>')
    return '<ul class="catlist">' + "".join(items) + "</ul>"


def pager_link(q, cls, small, here_folder, top=False):
    if q is None:
        return "" if top else f'<span class="na {cls}"><small>{small}</small>—</span>'
    href = q["file"] if q["folder"] == here_folder else f"../{q['folder']}/{q['file']}"
    if top:
        sym = "‹" if cls == "pv" else "›"
        return f'<a href="{href}" title="{small}：{int(q["id"])}. {html.escape(q["title"])}" aria-label="{small}">{sym}</a>'
    return (f'<a class="{cls}" href="{href}"><small>{small}</small>{int(q["id"])}. '
            f'{html.escape(q["title"])}</a>')


def build_page(p, cats, probs, by_id, prog, specs):
    text = content_path(p).read_text(encoding="utf-8")
    dry = dryrun.widget_for(p, specs)
    meta, body, toc, problems = render(text, by_id, p, [(d[0], d[1], d[2]) for d in dry])
    issues = lint(text, p) + [f"無效交叉連結/殘留區塊：{x}" for x in problems]
    if not dry:
        issues.append("缺少 Dry Run 規格")
    else:
        issues += [f"Dry Run：{x}" for d in dry for x in d[4]]
        issues += [f"缺少核心解法的 Dry Run：{x}" for x in dryrun.coverage(p, specs[p["id"]])]
    built = [q for q in probs if content_path(q).exists()]
    i = built.index(p)
    prev_q = built[i - 1] if i > 0 else None
    next_q = built[i + 1] if i + 1 < len(built) else None
    cat_probs = [q for q in probs if q["category"] == p["category"]]
    cat = next(c for c in cats if c["name"] == p["category"])
    summary = meta.get("summary", "")
    keyidea = f'<p class="keyidea"><b>關鍵洞察</b>　{html.escape(summary)}</p>' if summary else ""
    premium = ' <span class="chip" title="LeetCode 付費題；NeetCode 網站可免費練習">LeetCode Premium</span>' if p["premium"] else ""
    page = fill(PAGE_T, css=PAGE_CSS, js=PAGE_JS, num=int(p["id"]), title=html.escape(p["title"]),
                summary_attr=html.escape(summary, quote=True), cat_anchor=f"cat-{cat['order']:02d}",
                category=html.escape(p["category"]), cat_count=len(cat_probs), pos=p["pos"],
                difficulty=p["difficulty"], premium=premium, url=p["url"], keyidea=keyidea, toc=toc,
                catlist=catlist_html(cat_probs, p, p["folder"]), body=body,
                prev=pager_link(prev_q, "pv", "上一題", p["folder"]),
                next=pager_link(next_q, "nx", "下一題", p["folder"]),
                top_prev=pager_link(prev_q, "pv", "上一題", p["folder"], True),
                top_next=pager_link(next_q, "nx", "下一題", p["folder"], True), built=BUILT)
    out = SITE / p["folder"] / p["file"]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    e = prog["problems"].setdefault(p["id"], {})
    e["built"] = BUILT
    e["solutions"] = sum(1 for f in fences(parse_front(text)[1]) if "solution" in f[1])
    e["lint"] = issues
    e["dryrun"] = (sum(d[3] for d in dry) if all(isinstance(d[3], int) for d in dry) else "fail") if dry else "missing"
    e["dryrun_solutions"] = [d[2] for d in dry]
    return issues


def build_index(cats, probs, dry_count=0):
    sections, nav = [], []
    total = sum(1 for p in probs if content_path(p).exists())
    diff = {"Easy": 0, "Medium": 0, "Hard": 0}
    for p in probs:
        diff[p["difficulty"]] += 1
    for c in cats:
        cp = [p for p in probs if p["category"] == c["name"]]
        anchor = f"cat-{c['order']:02d}"
        nav.append(f'<a href="#{anchor}">{c["order"]:02d} {html.escape(c["name"])}</a>')
        lis = []
        for p in cp:
            has = content_path(p).exists()
            meta = parse_front(content_path(p).read_text(encoding="utf-8"))[0] if has else {}
            su = meta.get("summary", "")
            tags = meta.get("tags", [])
            tags = tags if isinstance(tags, list) else [tags]
            s = " ".join([p["id"], str(int(p["id"])), p["title"], p["category"], c["zh"], su, " ".join(tags)]).lower()
            inner = (f'<span class="r1"><span class="no">{p["id"]}</span><span class="ti">{html.escape(p["title"])}</span>'
                     f'<span class="chip d-{p["difficulty"]}">{p["difficulty"]}</span></span>'
                     + (f'<span class="su">{html.escape(su)}</span>' if su else "")
                     + (f'<span class="tags">{html.escape(" · ".join(tags))}</span>' if tags else "")
                     + ("" if has else '<span class="su">（尚未收錄）</span>'))
            if has:
                lis.append(f'<li data-s="{html.escape(s, quote=True)}"><a class="pcard" href="{c["folder"]}/{p["file"]}">{inner}</a></li>')
            else:
                lis.append(f'<li data-s="{html.escape(s, quote=True)}"><div class="pcard na">{inner}</div></li>')
        sections.append(f'<section class="cat" id="{anchor}"><h2><span>{c["order"]:02d}. {html.escape(c["name"])}</span>'
                        f'<span class="zh">{html.escape(c["zh"])}</span><span class="cnt">{len(cp)} 題</span></h2>'
                        f'<ul class="plist">{"".join(lis)}</ul></section>')
    stats = (f'<span class="chip">共 {len(probs)} 題 · 18 類</span>'
             f'<span class="chip">已收錄 {total} 題</span>'
             f'<span class="chip">互動 Dry Run {dry_count} 個核心解法</span>'
             f'<span class="chip d-Easy">Easy {diff["Easy"]}</span><span class="chip d-Medium">Medium {diff["Medium"]}</span>'
             f'<span class="chip d-Hard">Hard {diff["Hard"]}</span>')
    page = fill(INDEX_T, css=CSS, js=JS, stats=stats, catnav="".join(nav), cats="\n".join(sections), built=BUILT)
    (SITE / "index.html").write_text(page, encoding="utf-8")


def main(argv):
    cats, probs = load_meta()
    by_id = {p["id"]: p for p in probs}
    prog = load_progress()
    specs = dryrun.load_specs()
    targets = [by_id[a] for a in argv] if argv else [p for p in probs if content_path(p).exists()]
    bad = 0
    for p in targets:
        if not content_path(p).exists():
            print(f"skip {p['id']}（無內容）")
            continue
        issues = build_page(p, cats, probs, by_id, prog, specs)
        if issues:
            bad += 1
            print(f"[WARN] {p['id']} {p['slug']}: {'; '.join(issues)}")
    build_index(cats, probs, sum(len(v) for v in specs.values()))
    s = save_progress(prog)
    print(f"built {len(targets)} pages; issues in {bad}; summary={s}")


if __name__ == "__main__":
    main(sys.argv[1:])
