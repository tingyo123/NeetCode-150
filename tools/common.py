"""共用：題目清單、內容解析、進度紀錄。"""
import json
import re
import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SITE = ROOT / "site"
TEMPLATE = ROOT / "template"
PROGRESS = ROOT / "progress.json"

FENCE_RE = re.compile(r"^```([^\n`]*)\n(.*?)\n```[ \t]*$", re.S | re.M)
ATTR_RE = re.compile(r'(\w+)="([^"]*)"')
REQUIRED_SECTIONS = ["題目本質", "解法探索", "知識遷移"]


def load_meta():
    data = json.loads((ROOT / "problems.json").read_text(encoding="utf-8"))
    return data["categories"], data["problems"]


def content_path(p):
    return CONTENT / f"{p['id']}-{p['slug']}.md"


def parse_front(text):
    """極簡 front matter：key: value 與 key: [a, b]。"""
    meta = {}
    if text.startswith("---\n"):
        end = text.index("\n---", 4)
        for line in text[4:end].splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            v = v.strip()
            if v.startswith("[") and v.endswith("]"):
                v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
            meta[k.strip()] = v
        text = text[end + 4:].lstrip("\n")
    return meta, text


def parse_info(info):
    info = info.strip()
    lang = info.split()[0] if info else ""
    rest = info[len(lang):]
    attrs = dict(ATTR_RE.findall(rest))
    flags = set(ATTR_RE.sub("", rest).split())
    return lang, flags, attrs


def fences(text):
    """回傳 [(info_lang, flags, attrs, code, match)]。"""
    out = []
    for m in FENCE_RE.finditer(text):
        lang, flags, attrs = parse_info(m.group(1))
        out.append((lang, flags, attrs, m.group(2), m))
    return out


def load_progress():
    if PROGRESS.exists():
        return json.loads(PROGRESS.read_text(encoding="utf-8"))
    return {"problems": {}}


def save_progress(prog):
    _, probs = load_meta()
    items = prog.setdefault("problems", {})
    summary = {"total": len(probs), "content": 0, "tests_pass": 0, "built": 0, "dryrun": 0, "layout_ok": 0}
    for p in probs:
        e = items.setdefault(p["id"], {"slug": p["slug"]})
        e["content"] = content_path(p).exists()
        if not e["content"]:
            for k in ("tests", "built", "solutions"):
                e.pop(k, None)
        summary["content"] += e["content"]
        summary["tests_pass"] += e.get("tests") == "pass"
        summary["built"] += bool(e.get("built"))
        summary["dryrun"] += isinstance(e.get("dryrun"), int)
        summary["layout_ok"] += e.get("layout") == "ok"
    prog["summary"] = summary
    prog["updated"] = datetime.datetime.now().isoformat(timespec="seconds")
    prog["problems"] = {k: items[k] for k in sorted(items, key=lambda x: [q["id"] for q in probs].index(x))}
    PROGRESS.write_text(json.dumps(prog, ensure_ascii=False, indent=1), encoding="utf-8")
    return summary
