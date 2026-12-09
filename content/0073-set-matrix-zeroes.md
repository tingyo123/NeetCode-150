---
summary: 必須先記錄「哪些列、哪些行要清零」再動手，否則新寫入的 0 會連鎖擴散；O(1) 空間的做法是借用第一列與第一行當標記陣列，並額外記住第一行本身是否要清零。
tags: [matrix, in-place, marker reuse]
---

## 題目本質

若 `m × n` 矩陣中某個元素為 0，就把它所在的**整列與整行**都設為 0。原地修改。

- `1 ≤ m, n ≤ 200`
- `[[1,1,1],[1,0,1],[1,1,1]] → [[1,0,1],[0,0,0],[1,0,1]]`
- 進階：O(m·n) 空間太浪費；O(m + n) 仍不是最好；能否做到 O(1)？

## 解法探索

### 邊掃描邊清零的問題

若掃描到 0 就立刻清空它的列與行，後面掃描到這些**新寫入的 0** 時會誤以為是原本的 0，繼續清空——最後整個矩陣都可能變成 0。

所以必須**分兩階段**：先記錄哪些列與行需要清零，再統一修改。

### 解法一：兩個標記集合，O(m + n) 空間（核心解法）

```python solution title="列/行標記 O(m+n)"
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        zero_rows, zero_cols = set(), set()
        for r in range(m):
            for c in range(n):
                if matrix[r][c] == 0:
                    zero_rows.add(r)
                    zero_cols.add(c)
        for r in range(m):
            for c in range(n):
                if r in zero_rows or c in zero_cols:
                    matrix[r][c] = 0
```

時間 O(m·n)，空間 O(m + n)。

### 解法二：借用第一列與第一行，O(1) 空間（核心解法）

#### 思路推導

標記需要 m + n 個位置。矩陣本身的**第一列**（n 格）和**第一行**（m 格）恰好可以存放這些標記：

> [!key]
> - `matrix[0][c] = 0` 表示「第 c 行要清零」；
> - `matrix[r][0] = 0` 表示「第 r 列要清零」。
>
> 衝突點：`matrix[0][0]` 同時屬於第一列與第一行。讓它代表「第 0 列要清零」，再用一個額外的變數 `first_col_zero` 記錄「第 0 行要清零」。

**修改順序很重要**：第一列和第一行存的是標記，必須**最後**才處理它們，否則標記會在使用前被覆蓋。

```python solution title="借用首列首行 O(1)"
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        first_col_zero = any(matrix[r][0] == 0 for r in range(m))
        for r in range(m):                            # 1. 記錄標記（第 0 行另外記）
            for c in range(1, n):
                if matrix[r][c] == 0:
                    matrix[r][0] = 0                  # 第 r 列要清零
                    matrix[0][c] = 0                  # 第 c 行要清零
        for r in range(1, m):                         # 2. 依標記清零內部（不碰首列首行）
            for c in range(1, n):
                if matrix[r][0] == 0 or matrix[0][c] == 0:
                    matrix[r][c] = 0
        if matrix[0][0] == 0:                         # 3. 第 0 列
            for c in range(n):
                matrix[0][c] = 0
        if first_col_zero:                            # 4. 第 0 行
            for r in range(m):
                matrix[r][0] = 0
```

**為什麼第 1 步內層從 c = 1 開始？** 第 0 行的資訊已經存在 `first_col_zero` 中；若 c = 0 也處理，`matrix[0][0]` 會被設為 0，混淆了「第 0 列要清零」的意義。

時間 O(m·n)，空間 O(1)。

## 解法比較

| 解法 | 空間 | 關鍵 |
|---|---|---|
| 複製矩陣 | O(mn) | 讀舊寫新 |
| 列/行標記 | O(m+n) | 只記錄需要的資訊 |
| 借用首列首行 | O(1) | 把標記存在矩陣本身，注意處理順序 |

## 知識遷移

- **兩階段修改**：當修改會影響之後的判斷時，先收集資訊再統一套用。生命遊戲（LeetCode 289）用「多狀態編碼」在原地同時保存新舊值——例如用 2 表示「原本活、即將死」。
- **借用輸入本身當額外空間**：[[0287]]、[[0268]] 的原地放置、[[0138]] 的交錯插入。
- **相關題目**：[[0048]]、[[0054]]、[[0036]]（列/行/宮的標記集合）。

```python test
s = Solution()
m = [[1,1,1],[1,0,1],[1,1,1]]; s.setZeroes(m); assert m == [[1,0,1],[0,0,0],[1,0,1]]
m = [[0,1,2,0],[3,4,5,2],[1,3,1,5]]; s.setZeroes(m); assert m == [[0,0,0,0],[0,4,5,0],[0,3,1,0]]
m = [[1]]; s.setZeroes(m); assert m == [[1]]
m = [[0]]; s.setZeroes(m); assert m == [[0]]
m = [[1,0]]; s.setZeroes(m); assert m == [[0,0]]
m = [[1],[0]]; s.setZeroes(m); assert m == [[0],[0]]
random.seed(269)
for _ in range(200):
    R, C = random.randint(1, 5), random.randint(1, 5)
    a = [[random.choice([0, 1, 2, 3, 4]) for _ in range(C)] for _ in range(R)]
    zr = {r for r in range(R) for c in range(C) if a[r][c] == 0}
    zc = {c for r in range(R) for c in range(C) if a[r][c] == 0}
    exp = [[0 if r in zr or c in zc else a[r][c] for c in range(C)] for r in range(R)]
    b = [row[:] for row in a]; s.setZeroes(b); assert b == exp
```
