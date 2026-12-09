---
summary: 看 s 的最後一個字元：不拿它去匹配（dp[i−1][j]），或在它等於 t 的最後一個字元時拿去匹配（dp[i−1][j−1]）；兩者相加。一維滾動時 j 要倒序。
tags: [dynamic programming, two sequences, counting, subsequence]
---

## 題目本質

計算 `s` 中有多少個**子序列**等於 `t`（不同的索引組合視為不同）。

- `1 ≤ len(s), len(t) ≤ 1000`，答案在 32 位元範圍內
- `s="rabbbit", t="rabbit" → 3`（三個 b 中選兩個）；`s="babgbag", t="bag" → 5`

## 解法探索

### 從列舉到計數

列舉 s 的所有子序列（2ⁿ 個）不可行。要計數，需要找到可以疊加的子問題。

### 雙序列狀態

> `dp[i][j]` = s 的前 i 個字元中，等於 t 的前 j 個字元的子序列數量。

### 看 s 的最後一個字元 `s[i−1]`

任何一個「s[:i] 中匹配 t[:j] 的子序列」，要嘛**沒有用到** `s[i−1]`，要嘛**用它匹配了 t 的最後一個字元** `t[j−1]`（子序列中 s[i−1] 是最後一個被選中的字元，只能對應 t 的最後一個字元）。兩類互斥：

> [!key]
> `dp[i][j] = dp[i−1][j] + (s[i−1] == t[j−1] ? dp[i−1][j−1] : 0)`
> 基底：`dp[i][0] = 1`（空的 t 在任何 s 中都有一個匹配：什麼都不選）；`dp[0][j>0] = 0`。

與 [[1143]] 的差異：LCS 取 max，這裡是計數所以相加；而且即使字元相同，也要加上「不用它」的情況（可能用後面或前面的相同字元）。

```diagram title="s = babgbag, t = bag（只列 dp[i][3]，即匹配完整 bag 的數量）"
i:   0  1  2  3  4  5  6  7
s:      b  a  b  g  b  a  g
       0  0  0  0  1  1  1  5    ← 最後一個 g 貢獻 dp[6][2] = 4（ba 的匹配數）
```

### 解法一：二維 DP（核心解法）

```python solution title="二維 DP O(mn)"
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        m, n = len(s), len(t)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = 1
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                dp[i][j] = dp[i - 1][j]
                if s[i - 1] == t[j - 1]:
                    dp[i][j] += dp[i - 1][j - 1]
        return dp[m][n]
```

時間 O(m·n)，空間 O(m·n)。

### 解法二：一維滾動，j 倒序（核心解法）

`dp[i][j]` 依賴上一列的 `dp[i−1][j]` 與 `dp[i−1][j−1]`。用一維陣列時，若 j 由大到小更新，`row[j−1]` 在被用到時仍是上一列的值——與 0/1 背包倒序的道理相同（[[0416]]）。

```python solution title="一維 O(n) 空間"
class Solution:
    def numDistinct(self, s: str, t: str) -> int:
        n = len(t)
        row = [1] + [0] * n
        for ch in s:
            for j in range(n, 0, -1):            # 倒序：row[j-1] 仍是上一列的值
                if ch == t[j - 1]:
                    row[j] += row[j - 1]
        return row[n]
```

這個寫法也可以這樣理解：每讀入 s 的一個字元 ch，對 t 中每個等於 ch 的位置 j，「以 ch 匹配 t[j−1]」可以接在所有「已匹配 t[:j−1]」的子序列之後。

**剪枝**：若 `len(s) < len(t)` 答案為 0；若 t 中某字元在 s 中的數量不足，也為 0。

### 過渡：記憶化遞迴

`count(i, j)` = s[i:] 中匹配 t[j:] 的數量：`count(i+1, j) + (s[i]==t[j] ? count(i+1, j+1) : 0)`。與 DP 等價。

## 知識遷移

- **計數型雙序列 DP**：「最後一個元素用或不用」的分類必須互斥。
- **倒序更新 = 「本輪的每個項目只能用一次」**：0/1 背包（[[0416]]、[[0494]]）與本題相同的原因——s 的每個字元在一個子序列中最多使用一次。
- 判斷子序列（LeetCode 392）：本題的可行性版本，雙指標即可。
- **相關題目**：[[1143]]、[[0072]]、[[0097]]、[[0010]]。

```python test
s = Solution()
assert s.numDistinct("rabbbit", "rabbit") == 3
assert s.numDistinct("babgbag", "bag") == 5
assert s.numDistinct("a", "b") == 0
assert s.numDistinct("abc", "abc") == 1
assert s.numDistinct("aaa", "a") == 3
assert s.numDistinct("a", "aa") == 0
random.seed(179)
import itertools
for _ in range(150):
    a = "".join(random.choice("ab") for _ in range(random.randint(1, 8)))
    b = "".join(random.choice("ab") for _ in range(random.randint(1, 3)))
    exp = sum(1 for idx in itertools.combinations(range(len(a)), len(b)) if "".join(a[i] for i in idx) == b)
    assert s.numDistinct(a, b) == exp
```
