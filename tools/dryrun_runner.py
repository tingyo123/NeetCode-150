"""Dry Run 追蹤子行程：以 sys.settrace 實際執行一題的核心解法，輸出每一步的狀態（JSON）。

由 tools/dryrun.py 以獨立子行程呼叫（PYTHONHASHSEED=0，結果可重現）。
stdin：{"prelude", "setup", "code", "spec"}；stdout：追蹤資料 JSON。

步驟語意（與 Python Tutor 相同）：步驟 k 代表「剛執行完第 L 行」，
顯示的狀態是執行該行之後、下一個事件發生時的所有呼叫框與物件。
"""
import ast
import json
import math
import random
import sys
import types
from collections import Counter, OrderedDict, defaultdict, deque

SOL = "<solution>"
MAX_STEPS = 700


class Fail(Exception):
    pass


SKIP = set()  # 規格的 skip：不追蹤的函式名稱（例如只做初始化的 __init__）


def traced(f):
    co = f.f_code
    return co.co_filename == SOL and not co.co_name.startswith("<") and co.co_name not in SKIP


class Tracer:
    def __init__(self, code, spec, g):
        self.lines = code.split("\n")
        self.spec = spec
        self.g = g
        self.pool, self.pidx = [], {}
        self.objn, self.keep = {}, []
        self.fids, self.fkeep = {}, []
        self.steps = []
        self.pending = None
        self.deferred = {}
        self.linecount = Counter()
        self.hide = set(spec.get("hide", []))
        self.rules = [self.compile_rule(r, i) for i, r in enumerate(spec.get("rules", []))]
        self.fired = Counter()
        self.error = None
        self.comp_lines = self.comprehension_lines(code)

    # ---------- 規則 ----------
    def find_lines(self, at):
        if isinstance(at, int):
            return {at}
        if at in ("", "*"):
            return set(range(1, len(self.lines) + 1))
        nth = None
        m = __import__("re").match(r"^(.*)@(\d+)$", at, __import__("re").S)
        if m:
            at, nth = m.group(1), int(m.group(2))
        hits = [i + 1 for i, l in enumerate(self.lines) if at in l]
        if nth is not None:  # 「文字@k」：第 k 個出現的行
            if not 1 <= nth <= len(hits):
                raise Fail(f"規則定位 {at!r}@{nth} 超出範圍（共 {len(hits)} 處）")
            return {hits[nth - 1]}
        if len(hits) != 1:
            raise Fail(f"規則定位 {at!r} 對應到 {len(hits)} 行（需剛好 1 行）：{hits}")
        return set(hits)

    def compile_rule(self, r, i):
        if isinstance(r, (list, tuple)):
            r = dict(zip(["at", "when", "say", "kind", "max"], r))
        r = dict(r)
        ats = r["at"] if isinstance(r["at"], list) else [r["at"]]
        r["lines"] = set().union(*[self.find_lines(a) for a in ats])
        r["id"] = i
        r.setdefault("when", "")
        r.setdefault("kind", "")
        if "ask" in r:
            r.setdefault("max", 1)
        for key in ("when", "ans"):
            if r.get(key):
                r["_" + key] = compile(r[key], f"<rule {i} {key}>", "eval")
        return r

    def fmt(self, tmpl, env):
        """範本：{運算式} 以 str() 代入、{運算式!r} 以 repr()；{{ 與 }} 為字面大括號。"""
        out, i, n = [], 0, len(tmpl)
        while i < n:
            ch = tmpl[i]
            if ch in "{}" and i + 1 < n and tmpl[i + 1] == ch:
                out.append(ch)
                i += 2
                continue
            if ch != "{":
                out.append(ch)
                i += 1
                continue
            depth, j, quote = 0, i + 1, None
            while j < n:
                c = tmpl[j]
                if quote:
                    if c == quote:
                        quote = None
                elif c in "'\"":
                    quote = c
                elif c in "([{":
                    depth += 1
                elif c in ")]}":
                    if c == "}" and depth == 0:
                        break
                    depth -= 1
                j += 1
            expr = tmpl[i + 1:j]
            conv = str
            if expr.endswith("!r"):
                expr, conv = expr[:-2], repr
            try:
                out.append(conv(eval(expr, dict(self.g, **env))))
            except Exception as e:
                raise Fail(f"範本錯誤 {tmpl!r} 的 {{{expr}}}：{type(e).__name__}: {e}")
            i = j + 1
        return "".join(out)

    def apply_rules(self, step, frame, ret, has_ret, phase="normal"):
        env = {}
        chain, f = [], frame
        while f is not None:  # 外層呼叫框的變數也可在範本中使用（內層優先）
            if traced(f):
                chain.append(f)
            f = f.f_back
        for fr in reversed(chain):
            env.update(fr.f_locals)
        env.update(_ret=ret if has_ret else None, _hasret=has_ret, _c=self.linecount[(step["l"])],
                   _d=step["d"], _i=len(self.steps))
        notes, ask = [], None
        for r in self.rules:
            if step["l"] not in r["lines"]:
                continue
            on_call = r.get("on") == "call"
            if (phase == "call" and not on_call) or (phase == "done" and on_call):
                continue
            if r.get("max") and self.fired[r["id"]] >= r["max"]:
                continue
            if r.get("_when"):
                try:
                    ok = eval(r["_when"], dict(self.g, **env))
                except Exception as e:
                    raise Fail(f"條件錯誤 {r['when']!r}（第 {step['l']} 行）：{type(e).__name__}: {e}")
                if not ok:
                    continue
            if "ask" in r:
                if ask is not None:
                    continue
                opts = []
                for o in r["opts"]:
                    o = self.fmt(o, env)
                    if o not in opts:
                        opts.append(o)
                try:  # 數值選項一律排序，避免正解位置洩題
                    opts.sort(key=lambda s: float(s))
                except ValueError:
                    pass
                try:
                    val = eval(r["_ans"], dict(self.g, **env))
                except Exception as e:
                    raise Fail(f"答案運算錯誤 {r['ans']!r}：{type(e).__name__}: {e}")
                if isinstance(val, bool) and len(opts) == 2 and not all(o in ("True", "False") for o in opts):
                    a = 0 if val else 1
                elif str(val) in opts:
                    a = opts.index(str(val))
                else:
                    raise Fail(f"預測答案 {val!r} 不在選項 {opts} 中（第 {step['l']} 行）")
                ask = {"q": self.fmt(r["ask"], env), "o": opts, "a": a}
                if r.get("why"):
                    ask["w"] = self.fmt(r["why"], env)
                self.fired[r["id"]] += 1
                continue
            notes.append([r["kind"], self.fmt(r["say"], env)])
            self.fired[r["id"]] += 1
        if notes:
            step["n"] = notes
        if ask:
            step["q"] = ask

    # ---------- 序列化 ----------
    def intern(self, v):
        s = json.dumps(v, ensure_ascii=False, separators=(",", ":"))
        i = self.pidx.get(s)
        if i is None:
            i = self.pidx[s] = len(self.pool)
            self.pool.append(v)
        return i

    def oid(self, obj):
        k = id(obj)
        if k not in self.objn:
            self.objn[k] = len(self.objn) + 1
            self.keep.append(obj)
        return self.objn[k]

    @staticmethod
    def is_obj(v):
        if isinstance(v, (type, types.ModuleType)) or callable(v):
            return False
        return hasattr(v, "__dict__") or bool(getattr(type(v), "__slots__", None))

    @staticmethod
    def attrs(v):
        if hasattr(v, "__dict__"):
            return list(vars(v).items())
        return [(s, getattr(v, s)) for s in type(v).__slots__ if hasattr(v, s)]

    def ser(self, v, heap, depth=0):
        if depth > 60:
            return {"r": "…"}
        if v is None or isinstance(v, bool):
            return v
        if isinstance(v, int):
            return v if abs(v) < 2 ** 53 else {"r": repr(v)}
        if isinstance(v, float):
            return {"r": repr(v)}
        if isinstance(v, str):
            return v
        d = depth + 1
        if isinstance(v, deque):
            return {"L": [self.ser(x, heap, d) for x in v], "c": "deque"}
        if isinstance(v, list):
            return {"L": [self.ser(x, heap, d) for x in v]}
        if isinstance(v, tuple):
            return {"T": [self.ser(x, heap, d) for x in v]}
        if isinstance(v, (set, frozenset)):
            try:
                items = sorted(v)
            except TypeError:
                items = sorted(v, key=repr)
            out = {"S": [self.ser(x, heap, d) for x in items]}
            if isinstance(v, frozenset):
                out["c"] = "frozenset"
            return out
        if isinstance(v, dict):
            out = {"D": [[self.ser(k, heap, d), self.ser(x, heap, d)] for k, x in v.items()]}
            if isinstance(v, Counter):
                out["c"] = "Counter"
            elif isinstance(v, defaultdict):
                out["c"] = "defaultdict"
            elif isinstance(v, OrderedDict):
                out["c"] = "OrderedDict"
            return out
        if isinstance(v, range):
            return {"r": repr(v)}
        if self.is_obj(v):
            n = self.oid(v)
            if n not in heap:
                heap[n] = None
                attrs = [[k, self.ser(x, heap, d)] for k, x in self.attrs(v) if not callable(x)]
                heap[n] = {"c": type(v).__name__, "a": attrs}
            return {"R": n}
        return {"r": "<" + type(v).__name__ + ">"}

    def frame_vars(self, f):
        co = f.f_code
        loc = f.f_locals
        names = []
        for n in co.co_varnames + co.co_cellvars:
            if n not in names and n not in co.co_freevars and n in loc:
                names.append(n)
        return names, loc

    def snapshot(self, top):
        frames, f = [], top
        while f is not None:
            if traced(f):
                frames.append(f)
            f = f.f_back
        frames.reverse()
        heap = {}
        st = []
        for fr in frames:
            names, loc = self.frame_vars(fr)
            vs = []
            for n in names:
                v = loc[n]
                if n in self.hide or callable(v) or isinstance(v, types.ModuleType):
                    continue
                if n == "self" and not self.attrs(v):
                    continue
                vs.append([n, self.intern(self.ser(v, heap))])
            co = fr.f_code
            args = [n for n in co.co_varnames[:co.co_argcount + co.co_kwonlyargcount] if n != "self"]
            st.append(self.intern([self.fid(fr), co.co_name, args, vs]))
        h = [[n, self.intern(heap[n])] for n in sorted(heap)]
        return st, h

    def fid(self, f):
        k = id(f)
        if k not in self.fids:
            self.fids[k] = len(self.fids) + 1
            self.fkeep.append(f)
        return self.fids[k]

    # ---------- 事件 ----------
    def depth(self, f):
        n = 0
        while f is not None:
            n += traced(f)
            f = f.f_back
        return n

    @staticmethod
    def is_descendant(f, anc):
        f = f.f_back if f is not None else None
        while f is not None:
            if f is anc:
                return True
            f = f.f_back
        return False

    def close(self, now, ret=None, has_ret=False):
        p = self.pending
        if p is None:
            return
        self.pending = None
        st, h = self.snapshot(now)
        step = {"l": p["l"], "k": p["k"], "d": p["d"], "s": st, "h": h}
        phase = p.get("phase", "normal")
        if p.get("ev"):
            step["e"] = p["ev"]
        if not has_ret and now is not None and now is not p["frame"] and self.is_descendant(now, p["frame"]):
            # 這一行呼叫了被追蹤的函式：此刻只是「呼叫中」，該行要等回到本框時才算完成
            step["e"] = "call"
            phase = "call"
            self.deferred[id(p["frame"])] = p["l"]
        if has_ret:
            step["r"] = self.intern(self.ser(ret, {}))
        self.apply_rules(step, p["frame"], ret, has_ret, phase)
        self.steps.append(step)
        if len(self.steps) > MAX_STEPS:
            raise Fail(f"步驟超過 {MAX_STEPS}，請換更小的輸入")

    def local_trace(self, frame, event, arg):
        try:
            if event == "line":
                ln = frame.f_lineno
                p = self.pending
                if p and p["frame"] is frame and p["l"] == ln and ln in self.comp_lines:
                    return self.local_trace
                self.close(frame)
                d = self.deferred.pop(id(frame), None)
                if d is not None:  # 先前呼叫子函式的那一行，到此才真正完成
                    self.pending = {"frame": frame, "l": d, "k": self.fid(frame), "d": self.depth(frame),
                                    "ev": "done", "phase": "done"}
                    self.close(frame)
                self.linecount[ln] += 1
                self.pending = {"frame": frame, "l": ln, "k": self.fid(frame), "d": self.depth(frame)}
            elif event == "return":
                p = self.pending
                if p and p["frame"] is frame:
                    self.close(frame, arg, True)
                else:
                    self.close(frame)
                    d = self.deferred.pop(id(frame), None)
                    self.pending = {"frame": frame, "l": d or frame.f_lineno, "k": self.fid(frame),
                                    "d": self.depth(frame), "ev": "ret", "phase": "done" if d else "normal"}
                    self.close(frame, arg, True)
        except Fail as e:
            self.error = str(e)
            sys.settrace(None)
            raise
        return self.local_trace

    def global_trace(self, frame, event, arg):
        if event == "call" and traced(frame):
            return self.local_trace
        return None

    @staticmethod
    def comprehension_lines(code):
        out = set()
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
                out.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
        return out


def driver_code(spec):
    if "ops" in spec:
        ops, args = spec["ops"], spec["args"]
        lines = [f"__obj = {ops[0]}(*{args[0]!r})", "__result__ = [None]"]
        for op, a in zip(ops[1:], args[1:]):
            lines.append(f"__result__.append(__obj.{op}(*{a!r}))")
        return "\n".join(lines)
    tree = ast.parse(spec["run"])
    last = tree.body[-1]
    if isinstance(last, ast.Expr):
        tree.body[-1] = ast.Assign(targets=[ast.Name("__result__", ast.Store())], value=last.value)
        ast.fix_missing_locations(tree)
    return compile(tree, "<driver>", "exec")


def show(v, g, spec=None):
    if spec and spec.get("show"):
        return repr(eval(spec["show"], dict(g, __result__=v)))
    if isinstance(v, g["ListNode"]):
        return repr(g["list_to_arr"](v))
    if isinstance(v, g["TreeNode"]):
        return repr(g["tree_to_arr"](v))
    if isinstance(v, list) and any(isinstance(x, (g["ListNode"], g["TreeNode"])) for x in v):
        return "[" + ", ".join(show(x, g) for x in v) + "]"
    if hasattr(v, "__dict__") and not callable(v):
        if hasattr(v, "next") and hasattr(v, "val"):
            out, seen = [], set()
            while v is not None and id(v) not in seen:
                seen.add(id(v))
                out.append(v.val)
                v = v.next
            return repr(out)
        return f"<{type(v).__name__}>"
    return repr(v)


def setup_globals(job):
    g = {"__name__": "__main__", "__builtins__": __builtins__}
    exec(compile(job["prelude"], "<prelude>", "exec"), g)
    if job.get("setup"):
        exec(compile(job["setup"], "<setup>", "exec"), g)
    exec(compile(job["code"], SOL, "exec"), g)
    # 註解範本可用的小工具
    g["L"] = lambda node: g["list_to_arr"](node)
    g["T"] = lambda root: g["tree_to_arr"](root)
    g["V"] = lambda node: None if node is None else node.val
    return g


def main():
    job = json.loads(sys.stdin.read())
    spec = job["spec"]
    random.seed(0)
    SKIP.update(spec.get("skip", []))
    g = setup_globals(job)
    drv = driver_code(spec)
    if job.get("plain"):  # 不追蹤，直接執行（一致性比對用）
        exec(drv, g)
        print(json.dumps({"result": show(g.get("__result__"), g, spec)}, ensure_ascii=False))
        return
    try:
        t = Tracer(job["code"], spec, g)
    except Fail as e:
        print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return
    sys.settrace(t.global_trace)
    try:
        exec(drv, g)
    except Fail:
        pass
    finally:
        sys.settrace(None)
    if t.error:
        print(json.dumps({"error": t.error}, ensure_ascii=False))
        return
    t.close(None)
    out = {"pool": t.pool, "steps": t.steps, "result": show(g.get("__result__"), g, spec)}
    unused = [r.get("at") for r in t.rules
              if t.fired[r["id"]] == 0 and (r["kind"] or "ask" in r) and not r.get("optional")]
    if unused:
        out["unused"] = unused
    print(json.dumps(out, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
