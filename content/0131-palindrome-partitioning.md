---
summary: 分割＝在每個位置決定「下一刀切在哪」；只有當切出的片段是回文時才往下遞迴。預先用 DP 算出所有子字串是否為回文，讓每次檢查 O(1)。
tags: [backtracking, palindrome, DP precompute]
---

## 題目本質

把字串 `s` 分割成若干子字串，使**每一段都是回文**，回傳所有可能的分割方式。

- `1 ≤ len(s) ≤ 16`，小寫字母
- `"aab" → [["a","a","b"],["aa","b"]]`；`"a" → [["a"]]`

## 解法探索

### 決策是什麼

從位置 `start` 開始，第一段可以是 `s[start:end]`，`end` 從 `start+1` 到 n。選了一段之後，剩下的 `s[end:]` 是同樣的問題。

> [!key]
> 回溯的每一層決定「下一段在哪裡結束」；只有 `s[start:end]` 是回文才往下走——這就是剪枝。到達字串尾端時，path 就是一種合法分割。

這與 [[0078]] 的「枚舉下一個」結構相同，只是選擇對象從「元素」換成「切點」。長度 n 的字串有 n−1 個可切位置，最多 2ⁿ⁻¹ 種分割。

### 回文檢查的成本

每次用雙指標檢查是 O(L)。同一個子字串在不同分支中會被反覆檢查——可以預先算好：

`pal[i][j]` = `s[i..j]` 是否為回文 = `s[i] == s[j]` 且（`j − i < 2` 或 `pal[i+1][j−1]`）。

依 i 由大到小填表，O(n²)。這是 [[0005]]、[[0647]] 的區間 DP。

### 解法一：回溯 + 回文預處理（核心解法）

```python solution title="回溯 + pal 表"
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1])

        res, path = [], []

        def dfs(start):
            if start == n:
                res.append(path[:])
                return
            for end in range(start, n):           # 第一段為 s[start..end]
                if pal[start][end]:
                    path.append(s[start:end + 1])
                    dfs(end + 1)
                    path.pop()

        dfs(0)
        return res
```

#### 複雜度

最壞情況（全為同一字母，如 `"aaaa…"`）每種切法都合法，共 2ⁿ⁻¹ 種，每種複製 O(n)：O(n·2ⁿ)。預處理 O(n²)。空間 O(n²)。

### 解法二：回溯 + 即時檢查（過渡解法）

不預處理，每次用 `t == t[::-1]` 檢查。最壞多一個 O(n) 因子，但 n ≤ 16 時差異很小；程式更短。

```python solution title="回溯 + 即時檢查"
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        res, path = [], []

        def dfs(start):
            if start == len(s):
                res.append(path[:])
                return
            for end in range(start + 1, len(s) + 1):
                t = s[start:end]
                if t == t[::-1]:
                    path.append(t)
                    dfs(end)
                    path.pop()

        dfs(0)
        return res
```

## 解法比較

| 解法 | 回文檢查 | 時間 |
|---|---|---|
| 即時檢查 | O(n) 每次 | O(n²·2ⁿ) 最壞 |
| 預處理 pal 表 | O(1) 每次 | O(n·2ⁿ) 最壞 |

## 知識遷移

- **「切割字串」型回溯**：[[0139]] Word Break 的列舉版本（LeetCode 140）、復原 IP 位址（LeetCode 93）——每一層決定下一段的結尾，合法才遞迴。
- **只問數量或最少次數 → DP**：最少回文分割次數（LeetCode 132）用 `dp[i] = min(dp[j] + 1)`（`s[j..i−1]` 為回文），O(n²)。當題目從「列出所有」變成「最佳值/計數」，回溯就應換成 DP。
- **回文區間 DP**：[[0005]]、[[0647]]。

```python test
s = Solution()
norm = lambda r: sorted(map(tuple, r))
assert norm(s.partition("aab")) == norm([["a","a","b"],["aa","b"]])
assert s.partition("a") == [["a"]]
assert norm(s.partition("efe")) == norm([["e","f","e"],["efe"]])
assert len(s.partition("aaaa")) == 8
for r in s.partition("abbab"):
    assert "".join(r) == "abbab" and all(t == t[::-1] for t in r)
```
