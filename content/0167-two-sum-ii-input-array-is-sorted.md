---
summary: 有序讓「和太小就只能右移左指標、和太大就只能左移右指標」——每一步都能安全排除一整列配對，O(n) 且 O(1) 空間。
tags: [two pointers, sorted, binary search]
---

## 題目本質

`numbers` 已**非遞減排序**，找兩個數使和為 `target`，回傳 **1-indexed** 索引 `[i, j]`（`i < j`）。保證恰有一解，同一元素不可用兩次，**只能使用 O(1) 額外空間**。

- `2 ≤ n ≤ 3×10⁴`
- `[2,7,11,15], 9 → [1,2]`；`[2,3,4], 6 → [1,3]`；`[-1,0], -1 → [1,2]`

## 解法探索

### 和 [[0001]] 的差別：多了「有序」，少了「空間」

雜湊表解法仍然正確，但違反 O(1) 空間要求。題目給了排序這個新結構，應該思考：**有序能讓我們排除什麼？**

### 從配對矩陣看雙指標

想像 n×n 的矩陣，`M[i][j] = numbers[i] + numbers[j]`（只看 `i < j` 的上三角）。因為陣列有序：

- 固定列 `i`，往右 `j` 增大，和**遞增**；
- 固定行 `j`，往下 `i` 增大，和**遞增**。

從右上角 `(l=0, r=n−1)` 出發：

- 若 `M[l][r] < target`：這一列中 `r` 已是最大的 j，整列 `M[l][*]` 都 < target → **排除第 l 列**，`l += 1`。
- 若 `M[l][r] > target`：這一行中 `l` 已是最小的 i，整行 `M[*][r]` 都 > target → **排除第 r 行**，`r -= 1`。

> [!key]
> 每一步排除一整列或一整行，而且排除的都是**不可能**的配對，所以不會錯過答案；最多 n 步後必然找到。

這也解釋了為何雙指標不是「猜測」，而是對搜尋空間的**嚴格剪枝**。

### 解法一：相向雙指標（核心解法）

```python solution title="雙指標 O(n) / O(1)"
class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        l, r = 0, len(numbers) - 1
        while l < r:
            s = numbers[l] + numbers[r]
            if s == target:
                return [l + 1, r + 1]       # 1-indexed
            if s < target:
                l += 1
            else:
                r -= 1
        return []
```

時間 O(n)，空間 O(1)。

### 解法二：固定一個數 + 二分搜尋（補充解法）

對每個 `i`，在 `numbers[i+1:]` 中二分搜尋 `target − numbers[i]`。O(n log n)、O(1) 空間。比雙指標慢，但當**只有一側有序**或需要回答很多次「某值的補數是否存在」時，二分更通用。

```python solution title="二分搜尋 O(n log n)"
class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        for i, x in enumerate(numbers):
            j = bisect_left(numbers, target - x, i + 1)   # 只在 i 右側搜尋
            if j < len(numbers) and numbers[j] == target - x:
                return [i + 1, j + 1]
        return []
```

## 解法比較

| 解法 | 時間 | 空間 | 依賴 |
|---|---|---|---|
| 雜湊表（[[0001]]） | O(n) | O(n) | 不需有序 |
| 二分搜尋 | O(n log n) | O(1) | 有序 |
| 雙指標 | O(n) | O(1) | 有序 + 兩端單調 |

## 知識遷移

**通用思維：單調性 → 可安全丟棄一端**。相向雙指標正確的前提是：移動某一端後，被跳過的那些配對都已被證明不可能更好。

- [[0015]]：固定一個數後套用本題，重點在去重。
- [[0011]]：一樣從兩端收縮，但丟棄理由是「較矮的邊再往內配只會更差」。
- [[0074]]：「從右上角出發，每步排除一列或一行」在二維有序矩陣搜尋（LeetCode 240）中是同一個想法。
- 變形：「和 ≤ target 的配對數」→ 當 `s ≤ target` 時，`l` 與 `(l, r]` 內每個元素的配對都成立，一次累加 `r − l` 對。

```python test
s = Solution()
assert s.twoSum([2,7,11,15], 9) == [1,2]
assert s.twoSum([2,3,4], 6) == [1,3]
assert s.twoSum([-1,0], -1) == [1,2]
assert s.twoSum([1,2,3,4,4,9,56,90], 8) == [4,5]
assert s.twoSum([5,25,75], 100) == [2,3]
```
