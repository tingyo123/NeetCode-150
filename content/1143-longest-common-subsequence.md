---
summary: 比較兩字串的最後一個字元：相同就一定能把它納入 LCS（dp[i−1][j−1] + 1）；不同則至少有一個不在 LCS 結尾，取 max(dp[i−1][j], dp[i][j−1])。這是所有雙序列 DP 的原型。
tags: [dynamic programming, two sequences, LCS]
---

## 題目本質

求兩個字串 `text1`、`text2` 的**最長公共子序列**（LCS）長度。子序列不要求連續，但保持相對順序。

- `1 ≤ len ≤ 1000`，小寫字母
- `"abcde", "ace" → 3`（"ace"）；`"abc", "abc" → 3`；`"abc", "def" → 0`

## 解法探索

### 兩個序列的狀態

單一序列的 DP 用「前 i 個元素」當狀態。兩個序列時自然擴展為：

`dp[i][j]` = `text1` 的前 i 個字元與 `text2` 的前 j 個字元的 LCS 長度。

### 看最後一個字元

設 `a = text1[i−1]`、`b = text2[j−1]`：

- **a == b**：存在一個最長的公共子序列以這個字元結尾（若某個 LCS 不以它結尾，可以把 LCS 的最後一個字元換成這對 a、b，長度不變）。所以 `dp[i][j] = dp[i−1][j−1] + 1`。
- **a ≠ b**：a 與 b 不可能同時是 LCS 的最後一對配對，至少有一個可以丟掉：`dp[i][j] = max(dp[i−1][j], dp[i][j−1])`。

> [!key]
> 若 `text1[i−1] == text2[j−1]`：`dp[i][j] = dp[i−1][j−1] + 1`；
> 否則：`dp[i][j] = max(dp[i−1][j], dp[i][j−1])`。
> 基底 `dp[0][*] = dp[*][0] = 0`（空字串）。

```diagram title="text1 = ace（列）, text2 = abcde（行）"
      ""  a  b  c  d  e
 ""    0  0  0  0  0  0
 a     0  1  1  1  1  1
 c     0  1  1  2  2  2
 e     0  1  1  2  2  3
```

### 解法一：二維 DP（核心解法）

```python solution title="二維 DP O(mn)"
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        return dp[m][n]
```

時間 O(m·n) = 10⁶，空間 O(m·n)。

### 解法二：一維滾動（補充解法）

依賴上方、左方、**左上方**三個格子。用一維陣列時，左上方的舊值在更新左邊時會被覆蓋，需要用一個變數 `diag` 暫存。

```python solution title="一維滾動 O(min(m,n)) 空間"
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        if len(text1) < len(text2):
            text1, text2 = text2, text1          # 讓一維陣列沿較短的字串
        dp = [0] * (len(text2) + 1)
        for a in text1:
            diag = 0                             # dp[i-1][j-1]
            for j, b in enumerate(text2, 1):
                up = dp[j]                       # dp[i-1][j]，即將被覆蓋
                dp[j] = diag + 1 if a == b else max(up, dp[j - 1])
                diag = up
        return dp[-1]
```

### 補充：還原 LCS 本身

從 `dp[m][n]` 往回走：字元相同就取它並往左上；否則往 `dp` 較大的方向走。需要完整的二維表。

```python solution title="填表後回溯還原 LCS"
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        lcs = []
        i, j = m, n
        while i and j:                        # 從右下角往回走
            if text1[i - 1] == text2[j - 1]:
                lcs.append(text1[i - 1])      # 相同：這個字元屬於 LCS，走左上
                i -= 1
                j -= 1
            elif dp[i - 1][j] >= dp[i][j - 1]:
                i -= 1                        # 往值較大的方向走
            else:
                j -= 1
        lcs.reverse()
        return len(lcs)                       # LeetCode 只要長度；"".join(lcs) 就是一個 LCS
```

## 知識遷移

**雙序列 DP 家族**——狀態都是 `dp[i][j]`（兩個前綴），差別在轉移：

| 題目 | 字元相同時 | 字元不同時 |
|---|---|---|
| 本題 LCS | 左上 + 1 | max(上, 左) |
| [[0072]] 編輯距離 | 左上 | 1 + min(上, 左, 左上) |
| [[0115]] 不同子序列計數 | 左上 + 上 | 上 |
| [[0097]] 交錯字串 | 依來源從上或左轉移 | — |
| [[0010]] 正規表示式 | 左上 | 依 `*` 與 `.` 分情況 |

- 最長回文子序列（LeetCode 516）= LCS(s, reverse(s))。
- 兩個字串的最小刪除和（LeetCode 712）、最短公共超序列（LeetCode 1092）。
- **與 [[0300]] 的關係**：若 text2 是 text1 排序後去重的結果，LCS 就是 LIS（但複雜度較差）。

```python test
s = Solution()
assert s.longestCommonSubsequence("abcde", "ace") == 3
assert s.longestCommonSubsequence("abc", "abc") == 3
assert s.longestCommonSubsequence("abc", "def") == 0
assert s.longestCommonSubsequence("bsbininm", "jmjkbkjkv") == 1
assert s.longestCommonSubsequence("a", "aaaa") == 1
random.seed(151)
import itertools
for _ in range(150):
    a = "".join(random.choice("abc") for _ in range(random.randint(1, 7)))
    b = "".join(random.choice("abc") for _ in range(random.randint(1, 7)))
    def subseqs(t): return {"".join(c) for r in range(len(t) + 1) for c in itertools.combinations(t, r)}
    exp = max(map(len, subseqs(a) & subseqs(b)))
    assert s.longestCommonSubsequence(a, b) == exp
```
