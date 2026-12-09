---
summary: dp[i][j] = s[i:] 是否匹配 p[j:]；若 p[j+1] 是 '*'，則 x* 要嘛匹配零次（跳過兩個字元），要嘛在首字元相符時吃掉 s 的一個字元並保留 x*；否則首字元相符就同時前進。
tags: [dynamic programming, two sequences, regex, memoization]
---

## 題目本質

實作支援 `.` 與 `*` 的正規表示式**完整匹配**（整個 s 必須被整個 p 匹配）：

- `.` 匹配任意單一字元；
- `*` 匹配**前一個元素**零次或多次。

限制：`1 ≤ len(s) ≤ 20`、`1 ≤ len(p) ≤ 20`；s 只含小寫字母；p 含小寫字母、`.`、`*`，且保證每個 `*` 前面都有合法字元。

- `"aa", "a" → False`；`"aa", "a*" → True`；`"ab", ".*" → True`；`"aab", "c*a*b" → True`；`"mississippi", "mis*is*p*." → False`

## 解法探索

### 為什麼要 DP

`x*` 可以匹配任意多次，造成分支：`a*` 面對 `"aaa"` 時可以吃 0、1、2、3 個 a。直接回溯在 `s = "aaaaaaaaaaaaaaaaaaab"`、`p = "a*a*a*a*…c"` 這類輸入上會指數爆炸。但匹配的後續只取決於「s 還剩哪些、p 還剩哪些」——狀態 `(i, j)`，共 21 × 21 個。

### 把 `x*` 當成一個單位

模式中的「元素」不是單一字元，而是**單一字元**或**字元 + `*`**。所以要看 `p[j+1]` 是否為 `*`：

> [!key]
> 令 `first = i < len(s) and p[j] in (s[i], '.')`（首字元是否相符）。
> - 若 `p[j+1] == '*'`：
>   - 匹配**零次**：`match(i, j+2)`（跳過 `x*`）；
>   - 匹配**至少一次**：`first and match(i+1, j)`（吃掉 s[i]，`x*` 保留，可以繼續吃）。
> - 否則：`first and match(i+1, j+1)`。
>
> 基底：`j == len(p)` 時，匹配成功 ⇔ `i == len(s)`。

注意：p 用完時 s 必須也用完；但 s 用完時 p 不一定要用完——剩下的 `a*b*` 可以匹配空字串。這由「匹配零次」的分支自然處理。

### 解法一：記憶化遞迴（核心解法）

```python solution title="自頂向下 O(mn)"
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        @lru_cache(maxsize=None)
        def match(i, j):
            if j == len(p):
                return i == len(s)
            first = i < len(s) and p[j] in (s[i], ".")
            if j + 1 < len(p) and p[j + 1] == "*":
                return match(i, j + 2) or (first and match(i + 1, j))
            return first and match(i + 1, j + 1)

        return match(0, 0)
```

時間 O(m·n)：每個狀態計算一次，每次 O(1)。空間 O(m·n)。

### 解法二：自底向上 DP（核心解法）

依賴方向是 `(i, j)` → `(i, j+2)`、`(i+1, j)`、`(i+1, j+1)`，所以 i 與 j 都由大到小計算。

```python solution title="自底向上 O(mn)"
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        m, n = len(s), len(p)
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[m][n] = True
        for i in range(m, -1, -1):                   # i 可以等於 m（s 已用完）
            for j in range(n - 1, -1, -1):
                first = i < m and p[j] in (s[i], ".")
                if j + 1 < n and p[j + 1] == "*":
                    dp[i][j] = dp[i][j + 2] or (first and dp[i + 1][j])
                else:
                    dp[i][j] = first and dp[i + 1][j + 1]
        return dp[0][0]
```

**i 從 m 開始**：s 為空時仍需計算 `dp[m][j]`（例如 `p = "a*"` 能匹配空字串）。

### 過渡：無記憶化的回溯

同樣的遞迴不加快取，正確但最壞指數時間——用 `s = "a"*20 + "b"`、`p = "a*"*10 + "c"` 這類輸入即可看到差異。

## 知識遷移

- **萬用字元匹配**（LeetCode 44）：`*` 匹配任意**序列**（不依附前一個字元），轉移變成 `dp[i][j] = dp[i][j+1] or dp[i+1][j]`。
- **把多字元的模式元素當成一個單位**：解析時向前看一個字元（lookahead），在編譯器的詞法分析中很常見。
- **相關題目**：[[0211]]（`.` 萬用字元在 Trie 上的 DFS）、[[0072]]、[[1143]]、[[0115]]、[[0097]]——同屬 `(i, j)` 雙序列 DP。

```python test
s = Solution()
cases = [("aa","a",False),("aa","a*",True),("ab",".*",True),("aab","c*a*b",True),
         ("mississippi","mis*is*p*.",False),("","a*b*",True),("a","",False),
         ("ab",".*c",False),("aaa","a*a",True),("aaa","ab*a*c*a",True),("a","ab*",True)]
for a, b, exp in cases:
    assert s.isMatch(a, b) is exp, (a, b)
assert s.isMatch("a" * 20, "a*" * 10 + "c") is False
import re as _re
random.seed(193)
for _ in range(300):
    t = "".join(random.choice("ab") for _ in range(random.randint(0, 6)))
    pat = ""
    for _ in range(random.randint(1, 5)):
        pat += random.choice("ab.") + ("*" if random.random() < 0.4 else "")
    assert s.isMatch(t, pat) == bool(_re.fullmatch(pat, t)), (t, pat)
```
