---
summary: 到達 (r, c) 的最後一步來自上方或左方，所以 paths[r][c] = paths[r−1][c] + paths[r][c−1]；一列一列滾動只需一維陣列。也可以直接用組合數 C(m+n−2, m−1)。
tags: [dynamic programming, grid, combinatorics]
---

## 題目本質

機器人從 `m × n` 網格左上角出發，每次只能**向右或向下**移動一格，求到達右下角的不同路徑數。

- `1 ≤ m, n ≤ 100`，答案 ≤ 2×10⁹
- `m=3, n=7 → 28`；`m=3, n=2 → 3`

## 解法探索

### 二維版的爬樓梯

[[0070]] 中，到達第 i 階的最後一步來自 i−1 或 i−2。這裡，到達 `(r, c)` 的最後一步來自**上方** `(r−1, c)`（向下走）或**左方** `(r, c−1)`（向右走），兩類互斥且完整：

> [!key]
> `dp[r][c] = dp[r−1][c] + dp[r][c−1]`；第一列與第一行都只有一條路（只能一直往右或一直往下），值為 1。

### 解法一：二維 DP → 一維滾動（核心解法）

計算第 r 列時只需要第 r−1 列。用一維陣列 `row[c]`，在更新前 `row[c]` 存的是上一列的值（上方），`row[c−1]` 已經是本列更新後的值（左方）：

```python solution title="一維滾動 O(mn) / O(n)"
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        row = [1] * n                     # 第一列全為 1
        for _ in range(1, m):
            for c in range(1, n):
                row[c] += row[c - 1]      # 上方（舊 row[c]）+ 左方（新 row[c-1]）
        return row[-1]
```

時間 O(m·n)，空間 O(n)。

### 解法二：組合數學（核心解法）

任何一條路徑都恰好由 `m−1` 次「下」與 `n−1` 次「右」組成，不同路徑就是這些步驟的不同排列方式：從 `m+n−2` 步中選出哪 `m−1` 步是「下」。

> 路徑數 = C(m+n−2, m−1)

```python solution title="組合數 O(min(m,n))"
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        return math.comb(m + n - 2, m - 1)
```

若不能用 `math.comb`，可以邊乘邊除：`res = res * (n − 1 + i) // i`，i = 1..m−1，每一步的結果都是整數（它就是 C(n−1+i, i)）。

### 過渡：暴力遞迴

`paths(r, c) = paths(r−1, c) + paths(r, c−1)` 不加記憶化，呼叫次數本身就等於答案量級（數十億），太慢。加上記憶化即等價於解法一。

## 解法比較

| 解法 | 時間 | 空間 | 推廣性 |
|---|---|---|---|
| DP | O(mn) | O(n) | 高：可加入障礙、權重 |
| 組合數 | O(min(m,n)) | O(1) | 低：只適用於無障礙的完整網格 |

**選擇依據**：一旦網格有障礙物（LeetCode 63）或要求最小路徑和（LeetCode 64），組合公式就失效，DP 只需改一行。

## 知識遷移

- **網格 DP 模板**：`dp[r][c]` 由上方、左方轉移；一維滾動陣列。
  - 不同路徑 II（有障礙）：障礙格 dp = 0。
  - 最小路徑和（LeetCode 64）：`+` 改成 `min(...) + grid[r][c]`。
  - 下降路徑最小和（LeetCode 931）：從上方三個格子轉移。
- **二維字串 DP 也是網格 DP**：[[1143]]、[[0072]]、[[0097]]、[[0115]] 的 `dp[i][j]` 同樣從上、左、左上轉移——把兩個字串的前綴長度當成網格座標。
- **滾動陣列的方向**：從左上轉移時要注意覆蓋順序（[[1143]] 需要額外保存左上角的舊值）。

```python test
s = Solution()
assert s.uniquePaths(3, 7) == 28
assert s.uniquePaths(3, 2) == 3
assert s.uniquePaths(1, 1) == 1
assert s.uniquePaths(1, 10) == 1
assert s.uniquePaths(10, 10) == 48620
assert s.uniquePaths(23, 12) == 193536720
```
