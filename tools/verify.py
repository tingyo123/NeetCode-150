#!/usr/bin/env python3
"""對每題的每個 ```python solution 區塊，分別執行該題的 ```python test 區塊。

執行順序：lc_prelude.py → setup 區塊 → 單一 solution 區塊 → test 區塊（獨立子行程、逾時保護）。
用法：python3 tools/verify.py            # 驗證全部已有內容的題目
      python3 tools/verify.py 0001 0002  # 只驗證指定題號
      python3 tools/verify.py --pending  # 只驗證尚未通過的題目
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from common import ROOT, load_meta, content_path, parse_front, fences, load_progress, save_progress

PRELUDE = (ROOT / "tools" / "lc_prelude.py").read_text(encoding="utf-8")


def run(code, timeout=60):
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "case.py"
        f.write_text(code, encoding="utf-8")
        try:
            r = subprocess.run([sys.executable, "-I", str(f)], capture_output=True, text=True,
                               timeout=timeout, cwd=d)
        except subprocess.TimeoutExpired:
            return False, "TIMEOUT"
        return r.returncode == 0, (r.stdout + r.stderr)[-1500:]


def verify(p):
    _, body = parse_front(content_path(p).read_text(encoding="utf-8"))
    fs = fences(body)
    setup = "\n\n".join(f[3] for f in fs if "setup" in f[1])
    tests = [f[3] for f in fs if "test" in f[1]]
    sols = [(f[2].get("title", f"solution#{i}"), f[3]) for i, f in enumerate(x for x in fs if "solution" in x[1])]
    if not sols or not tests:
        return "missing", ["缺少 solution 或 test 區塊"]
    errs = []
    for title, code in sols:
        for t in tests:
            ok, out = run("\n\n".join([PRELUDE, setup, code, t, 'print("OK")']))
            if not ok:
                errs.append(f"[{title}] {out.strip().splitlines()[-1] if out.strip() else out}")
    return ("pass" if not errs else "fail"), errs


def main(argv):
    _, probs = load_meta()
    prog = load_progress()
    pending = "--pending" in argv
    ids = [a for a in argv if not a.startswith("--")]
    targets = [p for p in probs if content_path(p).exists() and (not ids or p["id"] in ids)]
    if pending:
        targets = [p for p in targets if prog["problems"].get(p["id"], {}).get("tests") != "pass"]
    failed = 0
    for p in targets:
        status, errs = verify(p)
        e = prog["problems"].setdefault(p["id"], {})
        e["tests"] = status
        e["test_errors"] = errs
        mark = "✓" if status == "pass" else "✗"
        print(f"{mark} {p['id']} {p['slug']}" + ("" if status == "pass" else "\n    " + "\n    ".join(errs)))
        failed += status != "pass"
    s = save_progress(prog)
    print(f"verified {len(targets)}; failed {failed}; summary={s}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
