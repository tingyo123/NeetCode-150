#!/usr/bin/env python3
"""互動 Dry Run：規格載入、解法定位、實際執行追蹤、頁面元件生成與一致性檢查。

每題的規格在 dryrun/*.py 的 SPECS / EXTRA / SUPP 字典（見 dryrun/README.md）。
核心解法與補充解法都必須有 Dry Run；只有「過渡解法」不需要。追蹤在獨立子行程中以
sys.settrace 實際執行 content/*.md 裡的解法程式碼，因此每一步的狀態就是 Python 的真實狀態。

用法：python3 tools/dryrun.py            # 追蹤全部題目並做一致性檢查（不寫檔）
      python3 tools/dryrun.py 0001 0049  # 只檢查指定題號
      python3 tools/dryrun.py --stats    # 列出每題步數與註解數
      python3 tools/dryrun.py --todo     # 只列出還缺 Dry Run 的解法
"""
import html
import json
import os
import re
import runpy
import subprocess
import sys

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

from common import ROOT, load_meta, content_path, parse_front, fences

DRY = ROOT / "dryrun"
RUNNER = ROOT / "tools" / "dryrun_runner.py"
PRELUDE = (ROOT / "tools" / "lc_prelude.py").read_text(encoding="utf-8")
KINDS = {"decision": "決策", "invariant": "不變量", "prune": "剪枝", "pitfall": "易錯", "insight": "關鍵"}


def load_specs():
    """題號 → 規格串列（一題可有多個解法，各自一個 Dry Run；除 SPECS 外都要用 sol 指定解法）。

    SPECS：第一個核心解法；EXTRA：同一題的其他核心解法；SUPP：補充解法。"""
    specs = {}
    for f in sorted(DRY.glob("*.py")):
        g = runpy.run_path(str(f))
        for k, v in g.get("SPECS", {}).items():
            if k in specs:
                raise ValueError(f"重複的 Dry Run 規格 {k}（{f.name}）")
            specs[k] = [dict(x, _file=f.name) for x in (v if isinstance(v, list) else [v])]
        for group in ("EXTRA", "SUPP"):  # 同一題的其他核心解法 / 補充解法
            for k, v in g.get(group, {}).items():
                for x in (v if isinstance(v, list) else [v]):
                    if not x.get("sol"):
                        raise ValueError(f"{k} 的 {group} 規格必須指定 sol（{f.name}）")
                    specs.setdefault(k, []).append(dict(x, _file=f.name, _group=group))
    for k, lst in specs.items():
        sols = [x.get("sol") for x in lst if x.get("sol")]
        if len(sols) != len(set(sols)):
            raise ValueError(f"{k} 有重複指定同一個解法的 Dry Run 規格")
    return specs


def core_titles(body):
    """所有「核心解法」標題下的 solution 標題（依出現順序）。"""
    heads = list(HEAD_RE.finditer(body))
    sols = [f for f in fences(body) if "solution" in f[1]]
    out = []
    for i, h in enumerate(heads):
        if "核心解法" not in h.group(0):
            continue
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        out += [f[2].get("title", "") for f in sols if h.start() < f[4].start() < end]
    return out


HEAD_RE = re.compile(r"^#{2,3} .*$", re.M)


def is_transitional(heading):
    """「過渡解法」標題（不需要 Dry Run）；同時標為補充或核心的不算。"""
    return "過渡" in heading and "補充" not in heading and "核心" not in heading


def required_titles(body):
    """需要 Dry Run 的 solution 標題：除了「過渡解法」標題下的之外，全部（核心 + 補充）。"""
    heads = list(HEAD_RE.finditer(body))
    out = []
    for f in fences(body):
        if "solution" not in f[1]:
            continue
        above = [h.group(0) for h in heads if h.start() < f[4].start()]
        if above and is_transitional(above[-1]):
            continue
        out.append(f[2].get("title", ""))
    return out


def core_solution(body, title=None):
    """回傳 (標題, 程式碼, 插入位置)。預設取第一個「核心解法」標題下的第一個 solution。"""
    sols = [f for f in fences(body) if "solution" in f[1]]
    if title:
        cand = [f for f in sols if f[2].get("title") == title]
        if len(cand) != 1:
            raise ValueError(f"找不到標題為 {title!r} 的 solution")
        f = cand[0]
    else:
        heads = [m for m in HEAD_RE.finditer(body) if "核心解法" in m.group(0)]
        if not heads:
            raise ValueError("找不到「核心解法」標題")
        h = heads[0]
        nxt = [m.start() for m in HEAD_RE.finditer(body) if m.start() > h.start()]
        end = nxt[0] if nxt else len(body)
        cand = [f for f in sols if h.start() < f[4].start() < end]
        if not cand:
            raise ValueError("核心解法標題下沒有 solution 區塊")
        f = cand[0]
    pos = f[4].end()
    nxt = [m.start() for m in HEAD_RE.finditer(body) if m.start() > pos]
    return f[2].get("title", ""), f[3], (nxt[0] if nxt else len(body))


def setup_code(body):
    return "\n\n".join(f[3] for f in fences(body) if "setup" in f[1])


def run_job(job, timeout=60):
    env = dict(os.environ, PYTHONHASHSEED="0")
    r = subprocess.run([sys.executable, "-P", "-s", str(RUNNER)], input=json.dumps(job, ensure_ascii=False),
                       capture_output=True, text=True, timeout=timeout, env=env, cwd=str(ROOT / "tools"))
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()[-1500:])
    return json.loads(r.stdout)


def trace(p, spec):
    """回傳 (data, code, title, insert_pos, body)。data 含 error 時代表規格有誤。"""
    _, body = parse_front(content_path(p).read_text(encoding="utf-8"))
    title, code, pos = core_solution(body, spec.get("sol"))
    job = {"prelude": PRELUDE, "setup": setup_code(body), "code": code,
           "spec": {k: v for k, v in spec.items() if not k.startswith("_")}}
    data = run_job(job)
    return data, code, title, pos, job


def check(p, spec):
    """一致性檢查：追蹤兩次結果相同（可重現）、追蹤結果 = 不追蹤直接執行的結果、行號有效。"""
    data, code, title, pos, job = trace(p, spec)
    errs = []
    if "error" in data:
        return data, [data["error"]]
    if data.get("unused"):
        errs.append(f"從未觸發的規則：{data['unused']}")
    plain = run_job(dict(job, plain=True))
    if plain["result"] != data["result"]:
        errs.append(f"追蹤結果 {data['result']} ≠ 直接執行 {plain['result']}")
    again = run_job(job)
    if again != data:
        errs.append("兩次追蹤不一致（非決定性）")
    nlines = len(code.split("\n"))
    if any(not 1 <= s["l"] <= nlines for s in data["steps"]):
        errs.append("步驟行號超出程式碼範圍")
    if spec.get("expect") is not None and data["result"] != spec["expect"]:
        errs.append(f"結果 {data['result']} 與預期 {spec['expect']} 不符")
    if not spec.get("insights"):
        errs.append("缺少關鍵洞察總結")
    if not any(s.get("q") for s in data["steps"]):
        errs.append("沒有任何預測題")
    if not any(k for s in data["steps"] for k, _ in s.get("n", []) if k):
        errs.append("沒有任何關鍵步驟註解")
    return data, errs


# ---------- 頁面元件 ----------
FMT = HtmlFormatter(nowrap=True)


def code_lines_html(code):
    hl = highlight(code, PythonLexer(), FMT).rstrip("\n").split("\n")
    out = []
    for i, line in enumerate(hl, 1):
        out.append(f'<span class="ln" data-l="{i}"><span class="no" aria-hidden="true">{i}</span>{line or " "}</span>')
    return "".join(out)


def inline_md(text):
    """註解文字：`code` 與 **粗體**。"""
    t = html.escape(text)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    return t


def widget_html(p, spec, data, code, title):
    view = spec.get("view", {})
    shown_input = spec.get("input") or (
        "\n".join([json.dumps(spec["ops"], ensure_ascii=False), json.dumps(spec["args"], ensure_ascii=False)])
        if "ops" in spec else spec["run"])
    payload = {"pool": data["pool"], "steps": data["steps"], "result": data["result"], "view": view,
               "kinds": KINDS, "intro": spec.get("intro", "")}
    js = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    keys = []
    for i, s in enumerate(data["steps"], 1):
        for k, t in s.get("n", []):
            if k:
                keys.append(f'<li><span class="dr-k k-{k}">{KINDS[k]}</span> <small>步驟 {i}・第 {s["l"]} 行</small> {inline_md(t)}</li>')
    insights = "".join(f"<li>{inline_md(x)}</li>" for x in spec["insights"])
    n = len(data["steps"])
    return f'''<section class="dr" aria-label="互動 Dry Run">
<div class="dr-meta"><span class="dr-tag">逐步執行</span><span class="dr-sol">{html.escape(title)}</span><span class="dr-n">{n} 步・實際執行 Python 追蹤</span></div>
<div class="dr-in"><span>輸入</span><pre>{html.escape(shown_input)}</pre></div>
<div class="dr-bar" hidden></div>
<div class="dr-main">
<div class="dr-codew"><pre class="dr-code"><code class="hl">{code_lines_html(code)}</code></pre></div>
<div class="dr-side" hidden><div class="dr-say" aria-live="polite"></div><div class="dr-state"></div></div>
</div>
<div class="dr-static"><p>需要 JavaScript 才能逐步播放；以下是執行過程中的關鍵步驟（共 {n} 步，輸出 <code>{html.escape(data["result"])}</code>）。</p><ol>{"".join(keys)}</ol></div>
<div class="dr-sum"><b>本題關鍵洞察</b><ol>{insights}</ol></div>
<script type="application/json" class="dr-data">{js}</script>
</section>'''


def coverage(p, lst):
    """檢查每個核心解法與補充解法都有 Dry Run，回傳缺少的解法標題。"""
    _, body = parse_front(content_path(p).read_text(encoding="utf-8"))
    have = set()
    for spec in lst:
        have.add(core_solution(body, spec.get("sol"))[0])
    need = core_titles(body) + required_titles(body)
    return list(dict.fromkeys(t for t in need if t not in have))


def widget_for(p, specs):
    """build.py 使用：回傳 [(插入位置, HTML, 解法標題, 步數或 "fail", 問題清單)]（沒有規格時回傳空串列）。"""
    out = []
    for spec in specs.get(p["id"], []):
        data, code, title, pos, _ = trace(p, spec)
        if "error" in data:
            out.append((pos, "", title, "fail", [data["error"]]))
        else:
            out.append((pos, widget_html(p, spec, data, code, title), title, len(data["steps"]), []))
    return out


def main(argv):
    _, probs = load_meta()
    specs = load_specs()
    stats = "--stats" in argv
    if "--todo" in argv:
        n = 0
        for p in probs:
            try:
                lack = coverage(p, specs.get(p["id"], []))
            except Exception as e:  # noqa: BLE001
                lack = [f"{type(e).__name__}: {e}"]
            for t in lack:
                n += 1
                print(f"{p['id']} {p['slug']}: {t}")
        print(f"缺少 {n} 個")
        return 1 if n else 0
    ids = [a for a in argv if not a.startswith("--")]
    targets = [p for p in probs if not ids or p["id"] in ids]
    bad = missing = 0
    count = 0
    for p in targets:
        lst = specs.get(p["id"])
        if not lst:
            missing += 1
            if ids:
                print(f"- {p['id']} 沒有 Dry Run 規格")
            continue
        try:
            lack = coverage(p, lst)
        except Exception as e:  # noqa: BLE001
            lack = [f"{type(e).__name__}: {e}"]
        if lack:
            bad += 1
            print(f"✗ {p['id']} {p['slug']}\n    缺少 Dry Run 的解法：{lack}")
        for spec in lst:
            count += 1
            try:
                data, errs = check(p, spec)
            except Exception as e:  # noqa: BLE001
                data, errs = {}, [f"{type(e).__name__}: {e}"]
            n = len(data.get("steps", []))
            notes = sum(1 for s in data.get("steps", []) for k, _ in s.get("n", []) if k)
            asks = sum(1 for s in data.get("steps", []) if s.get("q"))
            label = f"{p['id']} {p['slug']} [{spec.get('sol') or '核心解法'}]"
            if errs:
                bad += 1
                print(f"✗ {label}\n    " + "\n    ".join(errs))
            elif stats or ids:
                print(f"✓ {label}: {n} 步、{notes} 個關鍵註解、{asks} 個預測、輸出 {data['result']}")
    print(f"dry runs {count}；", end="")
    print(f"checked {len(targets) - missing}; failed {bad}; missing spec {missing}")
    return 1 if bad or (missing and not ids) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
