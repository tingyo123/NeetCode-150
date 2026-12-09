---
summary: 對齊兩字串的最後一個字元：相同則不需操作（左上）；否則三選一——替換（左上 +1）、刪除 word1 的字元（上 +1）、插入 word2 的字元（左 +1）。
tags: [dynamic programming, two sequences, Levenshtein]
---

## 題目本質

把 `word1` 轉換成 `word2` 的最少操作次數，可用操作：**插入**一個字元、**刪除**一個字元、**替換**一個字元。

- `0 ≤ len ≤ 500`，小寫字母
- `"horse" → "ros"：3`（h→r 替換、刪 r、刪 e）；`"intention" → "execution"：5`

## 解法探索

### 狀態

> `dp[i][j]` = 把 `word1[:i]` 轉成 `word2[:j]` 的最少操作數。

基底：`dp[i][0] = i`（刪掉全部 i 個）、`dp[0][j] = j`（插入全部 j 個）。

### 看兩個前綴的最後一個字元

設 `a = word1[i−1]`、`b = word2[j−1]`。最佳操作序列中，word2 的最後一個字元 b 是怎麼來的？

- **a == b**：直接對齊，不需操作：`dp[i−1][j−1]`。
- **a ≠ b**，三種可能：
  - **替換** a 為 b：`dp[i−1][j−1] + 1`；
  - **刪除** a（b 由 word1[:i−1] 的某處產生）：`dp[i−1][j] + 1`；
  - **插入** b（a 仍要與 word2[:j−1] 對齊）：`dp[i][j−1] + 1`。

> [!key]
> `a == b`：`dp[i][j] = dp[i−1][j−1]`
> `a != b`：`dp[i][j] = 1 + min(dp[i−1][j−1], dp[i−1][j], dp[i][j−1])`
> 左上 = 替換（或相同時免費對齊）、上 = 刪除、左 = 插入。

**a == b 時為什麼直接取左上？** 可以證明此時「刪除 a」或「插入 b」不會更好：`dp[i−1][j−1] ≤ dp[i−1][j] + 1`（相鄰格子差值最多 1），所以免費對齊至少一樣好。

```diagram title="horse → ros"
        ""  r  o  s
   ""    0  1  2  3
   h     1  1  2  3
   o     2  2  1  2
   r     3  2  2  2
   s     4  3  3  2
   e     5  4  4  3
```

### 解法一：二維 DP（核心解法）

```python solution title="二維 DP O(mn)"
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = i
        for j in range(n + 1):
            dp[0][j] = j
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i - 1] == word2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j - 1],   # 替換
                                       dp[i - 1][j],       # 刪除
                                       dp[i][j - 1])       # 插入
        return dp[m][n]
```

時間 O(m·n) = 2.5×10⁵，空間 O(m·n)。

### 解法二：一維滾動（補充解法）

與 [[1143]] 相同，需要暫存左上角的舊值。

```python solution title="一維 O(n) 空間"
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        n = len(word2)
        row = list(range(n + 1))                     # dp[0][*]
        for i, a in enumerate(word1, 1):
            diag, row[0] = row[0], i                 # diag = dp[i-1][0]
            for j, b in enumerate(word2, 1):
                up = row[j]                          # dp[i-1][j]
                row[j] = diag if a == b else 1 + min(diag, up, row[j - 1])
                diag = up
        return row[n]
```

### 過渡：記憶化遞迴

`dist(i, j)` 處理 `word1[i:]` 與 `word2[j:]`，從前往後對齊——轉移完全對稱。

## 知識遷移

- **編輯距離（Levenshtein distance）** 用於拼字檢查、DNA 序列比對（權重不同的版本）、`diff` 工具（只有插入/刪除時等價於 LCS：距離 = m + n − 2·LCS）。
- **限制操作的變形**：只能刪除（LeetCode 583）= m + n − 2·[[1143]]；編輯距離為 1 的判斷（LeetCode 161）可以 O(n) 雙指標。
- **相關題目**：[[1143]]、[[0115]]、[[0097]]、[[0010]]——都是在 `(i, j)` 網格上的雙序列 DP。

```python test
s = Solution()
assert s.minDistance("horse", "ros") == 3
assert s.minDistance("intention", "execution") == 5
assert s.minDistance("", "") == 0
assert s.minDistance("", "abc") == 3
assert s.minDistance("abc", "") == 3
assert s.minDistance("abc", "abc") == 0
assert s.minDistance("kitten", "sitting") == 3
random.seed(181)
for _ in range(150):
    a = "".join(random.choice("ab") for _ in range(random.randint(0, 6)))
    b = "".join(random.choice("ab") for _ in range(random.randint(0, 6)))
    @lru_cache(None)
    def d(i, j):
        if i == len(a): return len(b) - j
        if j == len(b): return len(a) - i
        if a[i] == b[j]: return d(i + 1, j + 1)
        return 1 + min(d(i + 1, j + 1), d(i + 1, j), d(i, j + 1))
    assert s.minDistance(a, b) == d(0, 0)
```
