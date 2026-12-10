---
summary: 每列遞增且下一列首元素大於上一列末元素，代表整個矩陣按列攤平後就是一個有序陣列；用 divmod 把一維索引映射回 (列, 行) 直接二分。
tags: [binary search, index mapping, matrix]
---

## 題目本質

`m × n` 矩陣滿足：

1. 每一列由左到右遞增；
2. 每一列的第一個數 **大於** 上一列的最後一個數。

判斷 `target` 是否在矩陣中，要求 O(log(m·n))。

- `1 ≤ m, n ≤ 100`
- `[[1,3,5,7],[10,11,16,20],[23,30,34,60]], target=3 → True`；`target=13 → False`

## 解法探索

### 第二個條件的意義

只有條件 1 時，矩陣是「每列各自有序」；加上條件 2，**整個矩陣按列優先順序讀出來就是一條嚴格遞增序列**：

```diagram title="按列攤平"
[ 1  3  5  7]
[10 11 16 20]   →   1 3 5 7 10 11 16 20 23 30 34 60
[23 30 34 60]       索引 0 … 11
```

所以題目本質就是 [[0704]]，只是索引需要轉換：

> [!key]
> 一維索引 `k` ↔ 二維位置 `(k // n, k % n)`，其中 n 是列寬（行數）。

### 解法一：虛擬攤平 + 一次二分（核心解法）

不需要真的建立攤平陣列，在二分時即時轉換索引即可。

```python solution title="一次二分 O(log(mn))"
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        m, n = len(matrix), len(matrix[0])
        l, r = 0, m * n - 1
        while l <= r:
            mid = (l + r) // 2
            row, col = divmod(mid, n)
            v = matrix[row][col]
            if v == target:
                return True
            if v < target:
                l = mid + 1
            else:
                r = mid - 1
        return False
```

**常見錯誤**：`divmod(mid, m)`——除數必須是**每列的元素數 n**，不是列數 m。在非方陣上才會暴露這個錯誤，所以測資要包含 m ≠ n。

### 解法二：兩次二分（補充解法）

先二分出「target 可能在哪一列」（最後一個首元素 ≤ target 的列），再在該列中二分。時間 O(log m + log n) = O(log(mn))，與解法一相同。優點是**不依賴攤平**：若某天條件 2 放寬為「每列首元素遞增」，第一步仍成立。

```python solution title="先找列，再找行"
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        firsts = [row[0] for row in matrix]
        i = bisect_right(firsts, target) - 1     # 最後一個首元素 <= target 的列
        if i < 0:
            return False
        j = bisect_left(matrix[i], target)
        return j < len(matrix[i]) and matrix[i][j] == target
```

（`firsts` 的建立是 O(m)；若要嚴格 O(log m)，第一步改為手寫二分直接讀 `matrix[mid][0]`。）

### 補充：右上角階梯搜尋

從右上角出發：比 target 大就左移（排除一行），比 target 小就下移（排除一列）。O(m + n)。在本題不是最優，但它是 **LeetCode 240（只保證每列、每行各自遞增）** 的標準解，因為那題無法攤平。原理與 [[0167]] 的「每步排除一整列或一整行」完全相同。

```python solution title="右上角階梯搜尋 O(m + n)"
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        r, c = 0, len(matrix[0]) - 1          # 從右上角出發
        while r < len(matrix) and c >= 0:
            v = matrix[r][c]
            if v == target:
                return True
            if v > target:
                c -= 1                        # 這一行往下只會更大：整行排除
            else:
                r += 1                        # 這一列往左只會更小：整列排除
        return False
```

## 解法比較

| 解法 | 時間 | 依賴的條件 |
|---|---|---|
| 攤平一次二分 | O(log mn) | 條件 1 + 2（全域有序） |
| 先列後行 | O(log m + log n) | 條件 1 + 每列首元素遞增 |
| 右上角階梯 | O(m + n) | 只需每列、每行各自遞增 |

選擇依據：**矩陣有序的程度**。越強的有序性，允許越快的搜尋。

## 知識遷移

- **索引映射**：多維結構只要存在一種線性化順序保持有序，就能套用一維演算法。`divmod(k, n)` 的映射也常用於把二維網格的節點編號成一維（併查集、BFS 中的 `r*n + c`）。
- **辨識線索**：「矩陣 + 有序 + 要求對數時間」。
- **相關題目**：[[0704]]（基礎二分）、[[0167]]（階梯淘汰）、[[0036]]（另一種二維索引映射）、[[0054]]、[[0048]]（矩陣座標變換）。

```python test
s = Solution()
M = [[1,3,5,7],[10,11,16,20],[23,30,34,60]]
assert s.searchMatrix(M, 3) is True
assert s.searchMatrix(M, 13) is False
assert s.searchMatrix(M, 60) is True
assert s.searchMatrix(M, 0) is False
assert s.searchMatrix(M, 61) is False
assert s.searchMatrix([[1]], 1) is True
assert s.searchMatrix([[1],[3]], 3) is True
assert s.searchMatrix([[1,3]], 2) is False
vals = [v for row in M for v in row]
for t in range(-1, 62):
    assert s.searchMatrix(M, t) == (t in vals)
```
