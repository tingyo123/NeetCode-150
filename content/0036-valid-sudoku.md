---
summary: 三種約束（列、行、3×3 宮）各是一組「不可重複」的集合；用 (r//3, c//3) 把格子映射到宮的編號，一次掃描同時檢查三者。
tags: [hash set, matrix, index mapping, bitmask]
---

## 題目本質

判斷一個 9×9 的**部分填寫**數獨盤面是否「目前有效」：

1. 每一列（row）的數字 1–9 不重複
2. 每一行（column）的數字 1–9 不重複
3. 每個 3×3 宮（box）的數字 1–9 不重複

空格以 `"."` 表示。**只檢查已填的數字是否違反規則，不需判斷能否解出。**

## 解法探索

### 拆解成 27 個「不可重複」的集合

規則本身就是 9 列 + 9 行 + 9 宮 = 27 個「集合內不可重複」的約束。每個已填格子 `(r, c, d)` 恰好屬於一個列、一個行、一個宮。逐格檢查它在這三個集合中是否已出現過，就是三次 [[0217]]。

唯一需要推導的是：**格子 `(r, c)` 屬於哪一個宮？**

> [!key]
> 宮的列座標是 `r // 3`、行座標是 `c // 3`（各為 0–2）。可以用元組 `(r//3, c//3)` 當鍵，或壓成單一編號 `(r//3)*3 + c//3`（0–8）。

```diagram title="(r//3, c//3) → 宮編號 (r//3)*3 + c//3"
        c: 0 1 2 | 3 4 5 | 6 7 8
r 0-2      box 0 | box 1 | box 2
r 3-5      box 3 | box 4 | box 5
r 6-8      box 6 | box 7 | box 8
```

### 解法一：27 個雜湊集合，一次掃描（核心解法）

```python solution title="雜湊集合"
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                b = (r // 3) * 3 + c // 3
                if d in rows[r] or d in cols[c] or d in boxes[b]:
                    return False
                rows[r].add(d)
                cols[c].add(d)
                boxes[b].add(d)
        return True
```

**一個集合的寫法**：把約束編碼成字串或元組，例如 `("r", r, d)`、`("c", c, d)`、`("b", r//3, c//3, d)`，全部放進同一個 `seen`。更短，本質相同。

### 解法二：位元遮罩（補充解法）

數字只有 1–9，每個集合可以用一個 9 位元整數表示：第 `d` 位為 1 代表 d 已出現。查詢與插入都是位元運算，常數更小、空間更省。

```python solution title="位元遮罩"
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
        for r in range(9):
            for c in range(9):
                if board[r][c] == ".":
                    continue
                bit = 1 << (int(board[r][c]) - 1)
                b = (r // 3) * 3 + c // 3
                if (rows[r] | cols[c] | boxes[b]) & bit:
                    return False
                rows[r] |= bit
                cols[c] |= bit
                boxes[b] |= bit
        return True
```

### 複雜度

盤面固定 81 格，嚴格來說是 O(1)；若推廣為 n×n（宮為 √n×√n），時間 O(n²)、空間 O(n²)（集合）或 O(n)（位元遮罩，每個遮罩 n 位元）。

## 解法比較

兩者思路完全相同，差別只在「集合」的表示法：`set` 通用直觀；位元遮罩在元素範圍小且固定時更省空間、更快，並且可以一次 `|` 合併三個集合做查詢。

## 知識遷移

- **座標映射**：把二維格子映射到「所屬群組」的技巧（`r//k, c//k`）也出現在分塊、網格雜湊（例如把平面座標分到格子裡做鄰近查詢）。對角線的映射是 `r − c`（主對角線）與 `r + c`（反對角線），在 [[0051]] 中用來 O(1) 檢查皇后衝突。
- **約束檢查 → 集合**：[[0051]] 正是在本題的「驗證」之上加入「回溯搜尋」；解數獨（LeetCode 37）亦然，並常用本題的位元遮罩加速。
- **位元遮罩表示小集合**：[[0078]]（以位元枚舉子集）、[[0338]]、[[0136]]。

```python test
s = Solution()
b1 = [["5","3",".",".","7",".",".",".","."],["6",".",".","1","9","5",".",".","."],[".","9","8",".",".",".",".","6","."],["8",".",".",".","6",".",".",".","3"],["4",".",".","8",".","3",".",".","1"],["7",".",".",".","2",".",".",".","6"],[".","6",".",".",".",".","2","8","."],[".",".",".","4","1","9",".",".","5"],[".",".",".",".","8",".",".","7","9"]]
assert s.isValidSudoku(b1) is True
b2 = [r[:] for r in b1]; b2[0][0] = "8"
assert s.isValidSudoku(b2) is False
empty = [["."] * 9 for _ in range(9)]
assert s.isValidSudoku(empty) is True
b3 = [["."] * 9 for _ in range(9)]; b3[0][0] = "1"; b3[2][2] = "1"   # 同宮重複
assert s.isValidSudoku(b3) is False
b4 = [["."] * 9 for _ in range(9)]; b4[0][0] = "1"; b4[8][0] = "1"   # 同行重複
assert s.isValidSudoku(b4) is False
b5 = [["."] * 9 for _ in range(9)]; b5[0][0] = "1"; b5[3][3] = "1"   # 不同列行宮
assert s.isValidSudoku(b5) is True
```
