---
summary: 維護上、下、左、右四條邊界，依「右→下→左→上」走完一圈後各自內縮一格；每走完一個方向就檢查邊界是否已交錯，避免單列或單行時重複輸出。
tags: [matrix, simulation, boundaries]
---

## 題目本質

依**順時針螺旋**順序回傳 `m × n` 矩陣的所有元素。

- `1 ≤ m, n ≤ 10`
- `[[1,2,3],[4,5,6],[7,8,9]] → [1,2,3,6,9,8,7,4,5]`
- `[[1,2,3,4],[5,6,7,8],[9,10,11,12]] → [1,2,3,4,8,12,11,10,9,5,6,7]`

## 解法探索

### 一圈一圈剝

螺旋順序就是從外到內一圈一圈走。每一圈由四段組成：

```diagram title="邊界內縮"
top    → 1  2  3  4      第一段：top 列，left..right，完成後 top += 1
         5  6  7  8      第二段：right 行，top..bottom，完成後 right −= 1
bottom → 9 10 11 12      第三段：bottom 列，right..left，完成後 bottom −= 1
         ↑        ↑      第四段：left 行，bottom..top，完成後 left += 1
        left    right
```

> [!key]
> 維護四條邊界 `top, bottom, left, right`。每走完一段，就把對應的邊界往內縮。**第三段與第四段之前必須再檢查邊界**：當剩下的只有一列（`top > bottom`）或一行（`left > right`）時，前兩段已經把它走完，再走就會重複。

### 解法一：四邊界模擬（核心解法）

```python solution title="四邊界內縮 O(mn)"
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        res = []
        top, bottom = 0, len(matrix) - 1
        left, right = 0, len(matrix[0]) - 1
        while top <= bottom and left <= right:
            for c in range(left, right + 1):            # 上：→
                res.append(matrix[top][c])
            top += 1
            for r in range(top, bottom + 1):            # 右：↓
                res.append(matrix[r][right])
            right -= 1
            if top <= bottom:                           # 還有未走的列
                for c in range(right, left - 1, -1):    # 下：←
                    res.append(matrix[bottom][c])
                bottom -= 1
            if left <= right:                           # 還有未走的行
                for r in range(bottom, top - 1, -1):    # 左：↑
                    res.append(matrix[r][left])
                left += 1
        return res
```

時間 O(m·n)，空間 O(1)（不計輸出）。

### 解法二：方向陣列 + 轉向（補充解法）

用方向向量 `(0,1),(1,0),(0,−1),(−1,0)` 前進，遇到邊界或已造訪的格子就轉向（右轉）。需要 visited 標記（或原地改值），但邏輯統一、不需要四段分別處理——在「螺旋矩陣 II」（LeetCode 59，按螺旋填入 1..n²）這類題目中更方便。

```python solution title="方向陣列 + 遇阻右轉"
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        m, n = len(matrix), len(matrix[0])
        seen = [[False] * n for _ in range(m)]
        dirs = ((0, 1), (1, 0), (0, -1), (-1, 0))
        r = c = d = 0
        res = []
        for _ in range(m * n):
            res.append(matrix[r][c])
            seen[r][c] = True
            nr, nc = r + dirs[d][0], c + dirs[d][1]
            if not (0 <= nr < m and 0 <= nc < n) or seen[nr][nc]:
                d = (d + 1) % 4                         # 右轉
                nr, nc = r + dirs[d][0], c + dirs[d][1]
            r, c = nr, nc
        return res
```

### 補充：剝掉第一列再旋轉

`res += matrix.pop(0)`，然後把剩下的矩陣**逆時針**旋轉 90°（`list(zip(*matrix))[::-1]`），重複直到矩陣為空。極短，但每次旋轉都是 O(mn)，總計 O(mn·min(m,n))。

```python solution title="剝掉第一列 + 逆時針旋轉"
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        matrix = [row[:] for row in matrix]   # 不修改輸入
        res = []
        while matrix:
            res += matrix.pop(0)              # 剝掉第一列
            matrix = [list(col) for col in zip(*matrix)][::-1]   # 剩下的逆時針旋轉 90°
        return res
```

## 解法比較

| 解法 | 時間 | 額外空間 | 特點 |
|---|---|---|---|
| 四邊界 | O(mn) | O(1) | 標準解，需小心單列/單行 |
| 方向陣列 | O(mn) | O(mn) | 邏輯統一，易改成填入 |
| 剝列 + 旋轉 | O(mn·min) | O(mn) | 最短，效率差 |

## 知識遷移

- **邊界內縮**是處理「由外往內」矩陣問題的通用方法：[[0048]] 的四點循環也是按層處理。
- **方向陣列**：網格走訪（[[0200]]）、機器人模擬（LeetCode 874）。
- 螺旋矩陣 II / III / IV（LeetCode 59、885、2326）：同一套模擬框架。
- **相關題目**：[[0048]]、[[0073]]。

```python test
s = Solution()
assert s.spiralOrder([[1,2,3],[4,5,6],[7,8,9]]) == [1,2,3,6,9,8,7,4,5]
assert s.spiralOrder([[1,2,3,4],[5,6,7,8],[9,10,11,12]]) == [1,2,3,4,8,12,11,10,9,5,6,7]
assert s.spiralOrder([[1]]) == [1]
assert s.spiralOrder([[1,2,3]]) == [1,2,3]
assert s.spiralOrder([[1],[2],[3]]) == [1,2,3]
assert s.spiralOrder([[1,2],[3,4],[5,6]]) == [1,2,4,6,5,3]
def ref(mt):
    mt = [r[:] for r in mt]; out = []
    while mt:
        out += mt.pop(0); mt = [list(x) for x in zip(*mt)][::-1]
    return out
for m in range(1, 7):
    for n in range(1, 7):
        mt = [[r * n + c for c in range(n)] for r in range(m)]
        assert s.spiralOrder(mt) == ref(mt)
```
