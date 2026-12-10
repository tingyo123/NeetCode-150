---
summary: 每個回文都有一個中心（字元或兩字元之間，共 2n−1 個）；從每個中心向外擴展到不對稱為止，O(n²) 時間 O(1) 空間。區間 DP 表達同一關係，Manacher 可達 O(n)。
tags: [palindrome, expand around center, interval DP, Manacher]
---

## 題目本質

回傳字串 `s` 中最長的回文**子字串**（連續）。

- `1 ≤ len(s) ≤ 1000`，由英數字組成
- `"babad" → "bab"`（`"aba"` 也正確）；`"cbbd" → "bb"`

## 解法探索

### 暴力的成本

枚舉 O(n²) 個子字串，每個用 O(n) 檢查 → O(n³)，n = 1000 時 10⁹，太慢。

### 回文的遞迴結構

`s[i..j]` 是回文 ⇔ `s[i] == s[j]` 且 `s[i+1..j−1]` 是回文（或長度 ≤ 2）。

也就是說，**回文是從中心往外一層層包起來的**。這給出兩種組織計算的方式：

1. **以中心為單位往外擴展**：每個回文都有唯一的中心。
2. **區間 DP**：`pal[i][j]` 依賴 `pal[i+1][j−1]`，按長度遞增（或 i 遞減）填表。

### 解法一：中心擴展（核心解法）

> [!key]
> 奇數長度的回文以某個字元為中心，偶數長度的回文以兩個相鄰字元之間為中心，共 `2n − 1` 個中心。從每個中心同時向左右擴展，直到兩側字元不相等或越界——這個中心能形成的最長回文就找到了。

```python solution title="中心擴展 O(n²) / O(1)"
class Solution:
    def longestPalindrome(self, s: str) -> str:
        def expand(l, r):
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1
                r += 1
            return l + 1, r                        # 回文為 s[l+1 : r]

        best_l, best_r = 0, 1
        for i in range(len(s)):
            for l, r in (expand(i, i), expand(i, i + 1)):   # 奇數中心、偶數中心
                if r - l > best_r - best_l:
                    best_l, best_r = l, r
        return s[best_l:best_r]
```

**正確性**：每個回文子字串都有唯一的中心，從那個中心擴展必定涵蓋它（擴展到最大為止，包含所有較短的同中心回文）。

時間 O(n²)：2n−1 個中心，每次擴展最多 O(n)。空間 O(1)。實際上擴展常常很快停止，表現遠優於最壞情況。

### 解法二：區間 DP（核心解法：為後續題目鋪路）

```python solution title="區間 DP O(n²) / O(n²)"
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        best_l, best_len = 0, 1
        for i in range(n - 1, -1, -1):              # i 由大到小：保證 pal[i+1][*] 已算好
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):
                    pal[i][j] = True
                    if j - i + 1 > best_len:
                        best_l, best_len = i, j - i + 1
        return s[best_l: best_l + best_len]
```

**計算順序**：`pal[i][j]` 依賴 `pal[i+1][j−1]`（左下方的格子），所以 i 由大到小、j 由小到大。也可以按區間長度由短到長填。

時間 O(n²)，空間 O(n²)。比中心擴展多用空間，但 `pal` 表可以重複使用——[[0131]] 就需要它。

### 補充：Manacher 演算法

在字元之間插入分隔符（統一奇偶），利用已知回文的**對稱性**：若 i 在某個已知回文的右半部，則 i 的回文半徑至少是它的鏡像位置的半徑（受限於已知回文的邊界）。每個位置的擴展都從這個下界開始，右邊界只會往右推進，總時間 O(n)。面試中少見，知道其思想即可。

```python solution title="Manacher O(n)"
class Solution:
    def longestPalindrome(self, s: str) -> str:
        t = "#" + "#".join(s) + "#"           # 插入分隔符：奇偶長度的回文都變成奇數長度
        n = len(t)
        p = [0] * n                           # p[i]：以 t[i] 為中心的回文半徑 = 原字串中的回文長度
        center = right = 0                    # 目前右端最遠的回文：中心與右端
        for i in range(n):
            if i < right:
                p[i] = min(right - i, p[2 * center - i])    # 鏡像位置給出的下界
            while i - p[i] - 1 >= 0 and i + p[i] + 1 < n and t[i - p[i] - 1] == t[i + p[i] + 1]:
                p[i] += 1                     # 從下界繼續擴展
            if i + p[i] > right:
                center, right = i, i + p[i]
        best = max(range(n), key=lambda i: p[i])
        start = (best - p[best]) // 2         # 換算回原字串的起點
        return s[start:start + p[best]]
```

右端 `right` 只會往右推進，`while` 的每次成功擴展都會推進它，所以總時間 O(n)。

## 解法比較

| 解法 | 時間 | 空間 | 特點 |
|---|---|---|---|
| 暴力 | O(n³) | O(1) | 過渡 |
| 中心擴展 | O(n²) | O(1) | 實務首選 |
| 區間 DP | O(n²) | O(n²) | 回文表可重複利用 |
| Manacher | O(n) | O(n) | 最優，實作複雜 |

## 知識遷移

- [[0647]]：計數所有回文子字串——同樣兩種方法，把「取最長」改為「計數」。
- [[0131]]：回文分割，用本題的 `pal` 表加速回溯。
- **最長回文子序列**（LeetCode 516，不要求連續）：`dp[i][j] = dp[i+1][j−1] + 2`（兩端相等）或 `max(dp[i+1][j], dp[i][j−1])`——等價於 s 與 reverse(s) 的 [[1143]] 最長公共子序列。
- **區間 DP 的計算順序**：依賴「更小的區間」，按長度或按 i 倒序。[[0312]] 也是區間 DP。

```python test
s = Solution()
assert s.longestPalindrome("babad") in ("bab", "aba")
assert s.longestPalindrome("cbbd") == "bb"
assert s.longestPalindrome("a") == "a"
assert s.longestPalindrome("ac") in ("a", "c")
assert s.longestPalindrome("forgeeksskeegfor") == "geeksskeeg"
assert s.longestPalindrome("aaaa") == "aaaa"
random.seed(113)
for _ in range(200):
    t = "".join(random.choice("ab") for _ in range(random.randint(1, 12)))
    r = s.longestPalindrome(t)
    best = max(j - i for i in range(len(t)) for j in range(i + 1, len(t) + 1) if t[i:j] == t[i:j][::-1])
    assert r == r[::-1] and r in t and len(r) == best, t
```
