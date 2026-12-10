---
summary: s3 的前 i+j 個字元能否由 s1 前 i 個與 s2 前 j 個交錯組成，只取決於 s3[i+j−1] 來自 s1 還是 s2；dp[i][j] = (dp[i−1][j] 且 s1[i−1] 相符) 或 (dp[i][j−1] 且 s2[j−1] 相符)。
tags: [dynamic programming, two sequences, grid path]
---

## 題目本質

判斷 `s3` 是否由 `s1` 與 `s2` **交錯**而成：把 s1、s2 各自切成若干段，交替拼接（保持各自內部的順序），得到 s3。

- `0 ≤ len(s1), len(s2) ≤ 100`，`0 ≤ len(s3) ≤ 200`
- `s1="aabcc", s2="dbbca", s3="aadbbcbcac" → True`；`s3="aadbbbaccc" → False`；全空 → True
- 進階：O(len(s2)) 額外空間。

> 「交替切段」的定義等價於：s3 的每個字元依序取自 s1 或 s2，且兩者各自的字元順序不變。段數限制（相差至多 1）在這個等價形式下自動滿足。

## 解法探索

### 貪婪為何失敗

「能從 s1 取就從 s1 取」：當 s1 與 s2 下一個字元相同時，選錯來源可能在很後面才發現走不通。例如 s1 = "ab"、s2 = "ac"、s3 = "acab"：第一個 `a` 若取自 s1，接著需要 `c`，s1 給 `b`、s2 給 `a`，失敗；取自 s2 才對。需要考慮所有選擇。

### 狀態只需兩個指標

已經用了 s1 的前 i 個、s2 的前 j 個字元，那麼 s3 已匹配前 i+j 個。之後能否成功**只取決於 (i, j)**，與之前怎麼交錯無關——重疊子問題。

> [!key]
> `dp[i][j]` = s1 前 i 個與 s2 前 j 個能否交錯成 s3 前 i+j 個。
> s3 的第 i+j 個字元 `s3[i+j−1]` 要嘛來自 s1（`s1[i−1]`），要嘛來自 s2（`s2[j−1]`）：
> `dp[i][j] = (dp[i−1][j] and s1[i−1] == s3[i+j−1]) or (dp[i][j−1] and s2[j−1] == s3[i+j−1])`。

這等同於在 `(len1+1) × (len2+1)` 的網格上，從左上走到右下（每步往下 = 取 s1、往右 = 取 s2），只能走「字元相符」的邊——[[0062]] 的網格路徑，加上邊的合法條件。

先檢查 `len(s1) + len(s2) == len(s3)`，否則直接 False。

### 解法一：二維 DP（核心解法）

```python solution title="二維 DP O(mn)"
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False
        dp = [[False] * (n + 1) for _ in range(m + 1)]
        dp[0][0] = True
        for i in range(m + 1):
            for j in range(n + 1):
                if i and s1[i - 1] == s3[i + j - 1] and dp[i - 1][j]:
                    dp[i][j] = True
                if j and s2[j - 1] == s3[i + j - 1] and dp[i][j - 1]:
                    dp[i][j] = True
        return dp[m][n]
```

時間 O(m·n)，空間 O(m·n)。

### 解法二：一維滾動（核心解法：進階要求）

`dp[i][j]` 只依賴上方 `dp[i−1][j]` 與左方 `dp[i][j−1]`——與 [[0062]] 相同，可以壓成一維：更新前的 `row[j]` 是上方，`row[j−1]` 已是本列的左方。

```python solution title="一維 O(n) 空間"
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False
        row = [False] * (n + 1)
        for i in range(m + 1):
            for j in range(n + 1):
                if i == 0 and j == 0:
                    row[0] = True
                    continue
                from_up = i > 0 and row[j] and s1[i - 1] == s3[i + j - 1]
                from_left = j > 0 and row[j - 1] and s2[j - 1] == s3[i + j - 1]
                row[j] = from_up or from_left
        return row[n]
```

### 補充：記憶化 DFS / BFS

`dfs(i, j)` 嘗試從 s1 或 s2 取下一個字元，記憶化後與 DP 等價。也可以在 (i, j) 網格上做 BFS/DFS，只走合法的邊，看能否到達 (m, n)——當大多數狀態不可達時，搜尋可能比填滿整張表更快。

```python solution title="記憶化 DFS"
class Solution:
    def isInterleave(self, s1: str, s2: str, s3: str) -> bool:
        m, n = len(s1), len(s2)
        if m + n != len(s3):
            return False

        @lru_cache(maxsize=None)
        def dfs(i, j):                        # s1[i:] 與 s2[j:] 能否交錯出 s3[i+j:]
            if i == m and j == n:
                return True
            k = i + j
            if i < m and s1[i] == s3[k] and dfs(i + 1, j):
                return True
            if j < n and s2[j] == s3[k] and dfs(i, j + 1):
                return True
            return False

        return dfs(0, 0)
```

狀態 (i, j) 共 (m+1)(n+1) 個，每個只計算一次：O(mn)，與 DP 相同；差別在只會走到「可達」的狀態。

## 知識遷移

- **雙序列 DP 的網格觀點**：`dp[i][j]` 是網格上的點，轉移是往下、往右、往右下的邊。[[1143]]、[[0072]]、[[0115]]、[[0010]] 都可以這樣看。
- **「不同選擇可能在之後才分出對錯」→ DP，不能貪婪**。
- **相關題目**：[[0062]]、[[1143]]、[[0139]]。

```python test
s = Solution()
assert s.isInterleave("aabcc", "dbbca", "aadbbcbcac") is True
assert s.isInterleave("aabcc", "dbbca", "aadbbbaccc") is False
assert s.isInterleave("", "", "") is True
assert s.isInterleave("", "", "a") is False
assert s.isInterleave("ab", "ac", "acab") is True
assert s.isInterleave("a", "", "a") is True
random.seed(173)
for _ in range(150):
    a = "".join(random.choice("ab") for _ in range(random.randint(0, 5)))
    b = "".join(random.choice("ab") for _ in range(random.randint(0, 5)))
    if random.random() < 0.5:                       # 產生真正的交錯
        i = j = 0; c = []
        while i < len(a) or j < len(b):
            if j == len(b) or (i < len(a) and random.random() < 0.5): c.append(a[i]); i += 1
            else: c.append(b[j]); j += 1
        c = "".join(c)
    else:
        c = "".join(random.choice("ab") for _ in range(len(a) + len(b)))
    @lru_cache(None)
    def ok(i, j):
        if i + j == len(c): return True
        return (i < len(a) and a[i] == c[i + j] and ok(i + 1, j)) or (j < len(b) and b[j] == c[i + j] and ok(i, j + 1))
    assert s.isInterleave(a, b, c) == ok(0, 0)
```
