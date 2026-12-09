---
summary: 對每個 x，要找的不是「一對數」而是「target − x 這個值是否出現過」——把配對問題改寫成查詢問題，雜湊表一次掃描完成。
tags: [hash map, complement, one-pass]
---

## 題目本質

給定整數陣列 `nums` 與整數 `target`，回傳**兩個不同索引** `i, j`，使 `nums[i] + nums[j] == target`。題目保證**恰有一組解**，答案順序不限。

- `2 ≤ n ≤ 10⁴`，`-10⁹ ≤ nums[i], target ≤ 10⁹`
- 同一個元素不能用兩次（但值相同的兩個不同元素可以，例如 `[3,3], target=6`）
- 進階要求：低於 O(n²)

| 輸入 | 輸出 | 說明 |
|---|---|---|
| `nums=[2,7,11,15], target=9` | `[0,1]` | 2 + 7 = 9 |
| `nums=[3,2,4], target=6` | `[1,2]` | 不能用 `3+3`（同一元素） |
| `nums=[3,3], target=6` | `[0,1]` | 值相同、索引不同 |

## 解法探索

### 出發點：配對的成本在哪裡

最直接的想法是檢查所有配對 `(i, j)`，共 n(n−1)/2 組，O(n²)。n = 10⁴ 時約 5×10⁷ 次比較，Python 會非常吃力。

觀察雙重迴圈內層在做什麼：固定 `nums[i]` 後，內層其實只是在問——

> [!key]
> **「`target − nums[i]` 這個值，在陣列裡出現在哪個索引？」**

這是一個「**用值查索引**」的問題。內層迴圈用 O(n) 線性掃描回答它；如果能讓這個查詢變成 O(1)，整體就降到 O(n)。能用值做 O(1) 查詢的資料結構正是雜湊表（Python `dict`）。

還有另一條路：如果陣列有序，可以用雙指標從兩端夾逼（見 [[0167]]）。但本題要回傳**原始索引**，排序會打亂索引，需要額外保存 `(值, 原索引)`，成本 O(n log n)——作為對照，下面也簡述。

### 解法一：暴力枚舉（過渡解法）

```python solution title="暴力枚舉 O(n²)"
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):   # j 從 i+1 開始：避免重複配對與自己配自己
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []
```

時間 O(n²)、空間 O(1)。它的價值是揭示瓶頸：**內層迴圈是一次查詢**。

### 解法二：一次掃描雜湊表（核心解法）

#### 思路推導

把「查詢 `target − x` 的索引」交給 `dict`。關鍵問題是**何時把元素放進表**：

- 若先把所有元素放進表再查詢（兩次掃描），需要處理「查到自己」的情況：`[3,2,4], target=6` 時 3 會查到自己。
- 若**邊掃描邊查詢、查完才放入**，表裡永遠只有「目前元素之前」的元素，自然不會配到自己；而且任何一組解 `(i, j), i<j`，在掃到 `j` 時 `i` 一定已在表中——答案不會漏掉。

#### 核心原理

不變量：處理到索引 `j` 時，`seen` 恰好包含 `nums[0..j-1]` 的「值 → 索引」。
正確性：設唯一解為 `(i, j)`，`i < j`。掃到 `j` 時 `nums[i] = target − nums[j]` 已在 `seen`，必定命中並回傳。

重複值的處理：`[3,3]` 中第二個 3 覆蓋第一個 3 的索引也無妨——因為第二個 3 在被放入**之前**就已經完成查詢並命中了。

#### 程式實作

```python solution title="一次掃描雜湊表 O(n)"
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}                       # 值 -> 索引（只含目前位置之前的元素）
        for j, x in enumerate(nums):
            need = target - x
            if need in seen:            # 先查詢……
                return [seen[need], j]
            seen[x] = j                 # ……再放入，避免配到自己
        return []
```

**實作陷阱**

- 先放入再查詢，`[3,2,4], target=6` 會回傳 `[0,0]`。
- 回傳的是索引不是值。
- 用 `list.index()` 代替 `dict` 查詢會退化回 O(n²)。

#### 複雜度

- 時間 O(n)：每個元素一次 `dict` 查詢與一次插入，平均 O(1)。
- 空間 O(n)：最壞情況（解在最後）表中存 n−1 個元素。

### 解法三：排序 + 雙指標（補充解法）

保存 `(值, 原索引)` 後排序，左右指標夾逼：和太小則左指標右移，太大則右指標左移。原理（為何可以安全丟棄一端）在 [[0167]] 詳述。

```python solution title="排序 + 雙指標 O(n log n)"
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        arr = sorted((x, i) for i, x in enumerate(nums))
        l, r = 0, len(arr) - 1
        while l < r:
            s = arr[l][0] + arr[r][0]
            if s == target:
                return sorted([arr[l][1], arr[r][1]])
            if s < target:
                l += 1
            else:
                r -= 1
        return []
```

時間 O(n log n)、空間 O(n)。在本題劣於雜湊表，但若輸入**已排序**（[[0167]]）或要求 O(1) 額外空間，它就是首選。

## 解法比較

| 解法 | 時間 | 空間 | 思維模型 | 適用時機 |
|---|---|---|---|---|
| 暴力枚舉 | O(n²) | O(1) | 枚舉所有配對 | n 很小、作為基準 |
| 雜湊表一次掃描 | O(n) | O(n) | 配對 → 查詢補數 | 無序輸入、要原索引 |
| 排序 + 雙指標 | O(n log n) | O(n)（保存索引） | 單調性夾逼 | 已排序、或要求 O(1) 空間 |

選擇依據：**能不能用空間換時間**、**輸入是否有序**。雜湊表犧牲 O(n) 空間換掉一層迴圈；雙指標則依賴「有序」這個結構換掉一層迴圈。

## 知識遷移

**通用思維：補數查詢（complement lookup）**
當題目要找「滿足某等式的一對元素」，把等式改寫成「已知一邊，查另一邊」，再用雜湊表記錄已見過的那一邊。

**題型辨識線索**
- 「找一對 / 兩個元素使得 f(a, b) = 常數」且 f 可反解（`b = target − a`、`b = a ⊕ k`）。
- 要求 O(n) 而輸入無序。

**失效條件與調整**
- 要找**所有**不重複組合 → 需要去重，排序 + 雙指標更自然：[[0015]]。
- 條件是「和 ≤ target」或「最接近」而非相等 → 雜湊無法查詢不等式，改用排序 + 雙指標或二分。
- 「子陣列和 = k」→ 補數查詢搬到**前綴和**上：查 `prefix − k` 是否出現過（同一思想，對象換成前綴和）。

**模板**

```python title="補數查詢模板"
seen = {}
for j, x in enumerate(items):
    key = complement(x)          # 例如 target - x
    if key in seen:
        handle(seen[key], j)
    seen[x] = j                  # 先查後放，避免自配
```

**相關題目**
- [[0167]]：同題但已排序且要求 O(1) 空間 → 雙指標。
- [[0015]]：三數之和，固定一個數後化為兩數之和，重點變成去重。
- [[0217]]：同樣是「這個值是否見過」，雜湊集合的最基本形態。
- [[0128]]：雜湊集合做 O(1) 存在性查詢，查的是 `x − 1` 與 `x + 1`。

```python test
s = Solution()
assert sorted(s.twoSum([2, 7, 11, 15], 9)) == [0, 1]
assert sorted(s.twoSum([3, 2, 4], 6)) == [1, 2]
assert sorted(s.twoSum([3, 3], 6)) == [0, 1]
assert sorted(s.twoSum([-1, -2, -3, -4, -5], -8)) == [2, 4]
assert sorted(s.twoSum([0, 4, 3, 0], 0)) == [0, 3]
assert sorted(s.twoSum([1, 5, 9, 2], 11)) == [2, 3]
```
