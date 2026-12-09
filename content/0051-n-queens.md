---
summary: 每列恰放一個皇后，逐列決定放在哪一行；衝突只來自同一行、同一主對角線（r−c 相同）、同一反對角線（r+c 相同），用三個集合 O(1) 檢查並回溯。
tags: [backtracking, constraint, diagonal mapping, bitmask]
---

## 題目本質

在 `n × n` 棋盤上放 n 個皇后，使任兩者不在同一列、同一行或同一對角線上。回傳所有解，每個解以字串陣列表示（`Q` 為皇后、`.` 為空）。

- `1 ≤ n ≤ 9`
- `n = 4 → [[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]]`；`n = 1 → [["Q"]]`

## 解法探索

### 縮小搜尋空間

直接在 n² 格中選 n 格是 C(n², n)，n = 9 時約 2.6×10¹¹。但約束本身給出結構：

- **每一列恰好一個皇后**（同列不能兩個，n 列放 n 個）。

所以只需逐列決定「這一列的皇后在第幾行」——搜尋空間變成 nⁿ；再加上「每一行也恰好一個」，就是 n! 個排列（[[0046]]）。剩下的約束是對角線。

### O(1) 判斷對角線衝突

> [!key]
> 同一條主對角線（↘）上的格子，`r − c` 相同；同一條反對角線（↙）上的格子，`r + c` 相同。
> 維護三個集合：已使用的行 `cols`、主對角線 `diag1 = {r − c}`、反對角線 `diag2 = {r + c}`。位置 `(r, c)` 合法 ⇔ 三者皆不包含。

這與 [[0036]] 中用 `(r//3, c//3)` 把格子映射到宮的編號是同一技巧：**把幾何關係轉成可雜湊的鍵**。

### 解法一：逐列回溯 + 三集合（核心解法）

```python solution title="回溯 + 集合"
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        res = []
        queens = []                                  # queens[r] = 第 r 列皇后所在行
        cols, diag1, diag2 = set(), set(), set()

        def dfs(r):
            if r == n:
                res.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])
                return
            for c in range(n):
                if c in cols or (r - c) in diag1 or (r + c) in diag2:
                    continue                         # 剪枝：衝突
                queens.append(c)
                cols.add(c); diag1.add(r - c); diag2.add(r + c)
                dfs(r + 1)
                queens.pop()
                cols.remove(c); diag1.remove(r - c); diag2.remove(r + c)

        dfs(0)
        return res
```

#### 複雜度

搜尋樹節點數上界 O(n!)（每列可選的行數遞減），實際因對角線剪枝更少；每個解建構 O(n²)。空間 O(n)。n = 9 時共 352 個解，瞬間完成。

### 解法二：位元遮罩（補充解法）

三個集合都可以用整數的位元表示。下一列的可用位置：

`avail = ~(cols | d1 | d2) & ((1 << n) − 1)`

進入下一列時，主對角線遮罩**左移**一位、反對角線遮罩**右移**一位（對角線在下一列向旁邊平移一格）。用 `avail & −avail` 取出最低位的 1 逐一嘗試。

```python solution title="位元遮罩"
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        res, queens = [], []
        full = (1 << n) - 1

        def dfs(cols, d1, d2):
            if cols == full:
                res.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])
                return
            avail = full & ~(cols | d1 | d2)
            while avail:
                bit = avail & -avail                 # 最低位的可用位置
                avail ^= bit
                queens.append(bit.bit_length() - 1)
                dfs(cols | bit, (d1 | bit) << 1 & full, (d2 | bit) >> 1)
                queens.pop()

        dfs(0, 0, 0)
        return res
```

位元運算省去集合的雜湊與還原（遞迴參數是值，自動回溯），常數更小；只計算解的數量（N-Queens II，LeetCode 52）時尤其快。

## 解法比較

| 實作 | 衝突檢查 | 還原 | 特點 |
|---|---|---|---|
| 三個集合 | O(1) 雜湊 | 手動 remove | 最易讀 |
| 布林陣列（大小 n、2n−1、2n−1） | O(1) 索引 | 手動 | 介於兩者之間 |
| 位元遮罩 | O(1) 位元運算 | 自動（值參數） | 最快 |

## 知識遷移

- **約束滿足問題（CSP）的回溯**：選擇變數順序（逐列）、維護約束狀態、衝突即剪枝。數獨求解（LeetCode 37）是 [[0036]] 驗證 + 本題回溯。
- **對角線鍵 `r − c`、`r + c`**：矩陣對角線走訪（LeetCode 498）、主對角線排序（LeetCode 1329）。
- **位元遮罩狀態**：[[0078]]（子集枚舉）、[[0338]]、[[0191]]。`x & −x` 取最低位的 1 是常用技巧。
- **相關題目**：[[0046]]（排列）、[[0079]]（回溯中的狀態還原）。

```python test
s = Solution()
assert sorted(s.solveNQueens(4)) == sorted([[".Q..","...Q","Q...","..Q."],["..Q.","Q...","...Q",".Q.."]])
assert s.solveNQueens(1) == [["Q"]]
assert s.solveNQueens(2) == [] and s.solveNQueens(3) == []
counts = {4: 2, 5: 10, 6: 4, 7: 40, 8: 92, 9: 352}
for n, c in counts.items():
    sols = s.solveNQueens(n)
    assert len(sols) == c
    for b in sols[:5]:
        qs = [(r, row.index("Q")) for r, row in enumerate(b)]
        assert len({c for _, c in qs}) == n and len({r - c for r, c in qs}) == n and len({r + c for r, c in qs}) == n
```
