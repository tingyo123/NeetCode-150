---
summary: 把 i → nums[i] 看成鏈結串列的 next；值域 1..n 而索引 0..n 使得 0 沒有入邊、重複值有兩條入邊——重複數就是環的入口，用 Floyd 找到它。
tags: [Floyd cycle, functional graph, binary search on value, pigeonhole]
---

## 題目本質

陣列 `nums` 有 `n + 1` 個整數，每個值都在 `[1, n]` 之間。由鴿籠原理至少有一個重複值；題目保證**恰有一個值重複**（但可能重複多次）。找出它。

限制：**不可修改陣列**、只能用 **O(1) 額外空間**，時間需優於 O(n²)。

- `[1,3,4,2,2] → 2`；`[3,1,3,4,2] → 3`；`[3,3,3,3,3] → 3`

## 解法探索

### 常規工具都被禁止了

- 雜湊集合 → O(n) 空間 ✗
- 排序後找相鄰重複 → 修改陣列 ✗
- 原地標記（把 `nums[|x|]` 變負數）→ 修改陣列 ✗

剩下兩個方向：利用**值域**（只有 1..n）做二分，或者發現一個隱藏的結構。

### 解法一：在值域上二分（核心解法）

#### 思路推導

定義 `cnt(x)` = 陣列中 `≤ x` 的元素個數，設重複值為 d：
- `x < d`：`≤ x` 的元素都不是 d，而非 d 的值各出現至多一次，只能取自 `1..x` → `cnt(x) ≤ x`。
- `x ≥ d`：`> x` 的元素都不是 d，只能取自 `x+1..n` 且互異，至多 `n − x` 個 → `cnt(x) ≥ (n+1) − (n−x) = x+1 > x`。

> [!key]
> `ok(x) = cnt(x) > x` 是單調的，重複數 = **第一個使 ok 為真的 x**——又是 [[0704]] 的模板，只是二分的對象是值而非索引。

```python solution title="值域二分 O(n log n) / O(1)"
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        lo, hi = 1, len(nums) - 1            # 值域 [1, n]
        while lo < hi:
            mid = (lo + hi) // 2
            if sum(x <= mid for x in nums) > mid:
                hi = mid                     # 重複數在 [lo, mid]
            else:
                lo = mid + 1
        return lo
```

時間 O(n log n)，空間 O(1)。

### 解法二：Floyd 判環（核心解法：線性時間）

#### 發現隱藏的鏈結串列

把每個索引 i 看成節點，`i → nums[i]` 看成 `next` 指標。從索引 0 出發一路走下去：

- 值域是 `[1, n]`，**沒有任何指標指向 0**，所以 0 是串列的起點，不在環上。
- 共有 n+1 個節點，每個都有出邊 → 走下去必然重複造訪某節點 → **必定有環**。
- 環的入口是「被兩個不同節點指向」的節點。誰被兩個節點指向？就是**重複出現的值 d**（`nums[i] = nums[j] = d`，i ≠ j）。

```diagram title="nums = [1,3,4,2,2]"
索引:   0 → 1 → 3 → 2 → 4
                    ↑       │
                    └───────┘     nums[2]=4, nums[4]=2：入口 2 被 3 和 4 指向
```

> [!key]
> 重複數 = 從 0 出發的函式圖中環的入口 → 直接套用 [[0141]] 延伸的 Floyd 找入口演算法。

```python solution title="Floyd 判環 O(n) / O(1)"
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        slow = fast = 0
        while True:                          # 階段一：找到環內相遇點
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break
        slow2 = 0                            # 階段二：一個從起點、一個從相遇點，同速前進
        while slow != slow2:
            slow = nums[slow]
            slow2 = nums[slow2]
        return slow                          # 相遇處即環的入口
```

#### 正確性（入口定理）

設起點到入口距離 a、入口到相遇點距離 b、環長 c。相遇時慢指標走了 `a+b`、快指標 `2(a+b)`，差值 `a+b = kc`，故 `a = kc − b`。從相遇點再走 a 步恰好回到入口，與從起點走 a 步的指標同時抵達。（完整推導見 [[0141]]。）

時間 O(n)，空間 O(1)。

### 補充：位元計數

對每個位元 b，比較「陣列中第 b 位為 1 的數量」與「1..n 中第 b 位為 1 的數量」；前者較大的位元，就是重複數該位為 1 的位元。O(n log n)、O(1)，不修改陣列。思路與 [[0268]] 的 XOR 同族。

```python solution title="逐位元比較計數 O(n log n)"
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        n = len(nums) - 1
        res = 0
        for b in range(n.bit_length()):
            mask = 1 << b
            have = sum(1 for x in nums if x & mask)               # 陣列中第 b 位為 1 的個數
            expect = sum(1 for v in range(1, n + 1) if v & mask)  # 1..n 中第 b 位為 1 的個數
            if have > expect:                 # 多出來的 1 只能來自重複數
                res |= mask
        return res
```

## 解法比較

| 解法 | 時間 | 空間 | 修改陣列 | 關鍵洞察 |
|---|---|---|---|---|
| 雜湊集合 | O(n) | O(n) | 否 | — |
| 排序 | O(n log n) | O(1)* | 是 | 相鄰重複 |
| 原地標記負數 | O(n) | O(1) | 是 | 值當索引 |
| 值域二分 | O(n log n) | O(1) | 否 | 鴿籠 + 單調計數 |
| Floyd | O(n) | O(1) | 否 | 函式圖的環入口 |

約束越嚴，越需要找到題目更深的結構。

## 知識遷移

- **「值當索引」**：值域為 `[0, n]` 或 `[1, n]` 時，值可以當作陣列的位置——原地雜湊、原地標記、函式圖都源自於此。缺失的第一個正數（LeetCode 41）、找出所有重複（LeetCode 442）同源。
- **函式圖（functional graph）**：每個節點恰有一條出邊的圖，必定由「若干條鏈 + 環」組成。[[0202]] 的數字迭代也是函式圖。
- **二分答案 / 值域二分**：[[0875]]、[[0004]]。
- **相關題目**：[[0141]]、[[0268]]、[[0217]]。

```python test
s = Solution()
assert s.findDuplicate([1,3,4,2,2]) == 2
assert s.findDuplicate([3,1,3,4,2]) == 3
assert s.findDuplicate([3,3,3,3,3]) == 3
assert s.findDuplicate([1,1]) == 1
assert s.findDuplicate([2,2,2]) == 2
import random
random.seed(17)
for _ in range(300):
    n = random.randint(1, 10); d = random.randint(1, n)
    k = random.randint(2, n + 1)                       # d 出現 k 次
    others = random.sample([v for v in range(1, n + 1) if v != d], n + 1 - k)
    arr = [d] * k + others; random.shuffle(arr)
    snapshot = arr[:]
    assert s.findDuplicate(arr) == d, arr
    assert arr == snapshot
```
