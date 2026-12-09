---
summary: 旋轉陣列中「是否 ≤ 最後一個元素」是單調的布林性質——最小值正是第一個滿足它的位置；拿 nums[m] 與 nums[r] 比較即可判斷 m 在哪一段。
tags: [binary search, rotated array, predicate]
---

## 題目本質

升序、元素**互異**的陣列被旋轉了 1 到 n 次（例如 `[0,1,2,4,5,6,7]` → `[4,5,6,7,0,1,2]`），找出最小元素，要求 O(log n)。

- `1 ≤ n ≤ 5000`
- `[3,4,5,1,2] → 1`；`[4,5,6,7,0,1,2] → 0`；`[11,13,15,17] → 11`（旋轉 n 次＝未旋轉）

## 解法探索

### 陣列不再有序，二分還能用嗎？

二分需要的不是「有序」，而是一個**單調的判定**（[[0704]] 的「第一個 True」）。旋轉陣列由兩段遞增序列組成：

```diagram title="[4,5,6,7,0,1,2]"
值     4  5  6  7 | 0  1  2
段     ── 左段 ── | ─ 右段 ─
          (都 > last)   (都 ≤ last)   last = nums[-1] = 2
```

因為元素互異且原本升序：左段每個元素都**大於**右段每個元素，而右段的最後一個元素就是 `nums[-1]`。

> [!key]
> 定義 `ok(i) = nums[i] ≤ nums[-1]`。左段全為 False、右段全為 True——這是單調的！最小值 = 右段第一個元素 = **第一個 True**。

未旋轉的情況（右段是整個陣列）也成立：全部為 True，第一個 True 是索引 0。

### 解法一：與末端比較的二分（核心解法）

實作時常用 `nums[r]` 代替 `nums[-1]`：在搜尋區間 `[l, r]` 中，`nums[r]` 始終屬於「最小值所在段」或就是最小值本身，判斷結果與用 `nums[-1]` 一致，而且更直觀——

- `nums[m] > nums[r]`：m 在左段，最小值在 m **右側**，`l = m + 1`。
- `nums[m] < nums[r]`：m 在右段（`[m..r]` 遞增），最小值在 m 或其左側，`r = m`。

```python solution title="二分 O(log n)"
class Solution:
    def findMin(self, nums: List[int]) -> int:
        l, r = 0, len(nums) - 1
        while l < r:
            m = (l + r) // 2
            if nums[m] > nums[r]:
                l = m + 1         # 最小值在 (m, r]
            else:
                r = m             # 最小值在 [l, m]
        return nums[l]
```

**為什麼比較 `nums[r]` 而不是 `nums[l]`？** 若和 `nums[l]` 比較，`nums[m] > nums[l]` 時無法區分「m 在左段（最小值在右）」與「整段未旋轉（最小值就是 l）」。和右端比較則不存在這種歧義。

**為什麼 `l < r` 且 `r = m` 不會無窮迴圈？** `m = (l+r)//2 < r`，所以 `r = m` 一定縮小區間（見 [[0704]] 的終止性分析）。

#### 複雜度

時間 O(log n)，空間 O(1)。

### 補充：NeetCode 風格（記錄答案的閉區間版）

若 `nums[l] < nums[r]`，區間已有序，直接以 `nums[l]` 更新答案並結束；否則看 m 屬於哪段來移動。邏輯等價，但多一個提早結束條件，寫法較長、容易出錯，因此推薦上面的「第一個 True」形式。

```python solution title="閉區間 + 提早結束"
class Solution:
    def findMin(self, nums: List[int]) -> int:
        res = nums[0]
        l, r = 0, len(nums) - 1
        while l <= r:
            if nums[l] < nums[r]:          # 已有序
                res = min(res, nums[l])
                break
            m = (l + r) // 2
            res = min(res, nums[m])
            if nums[m] >= nums[l]:         # m 在左段
                l = m + 1
            else:
                r = m - 1
        return res
```

## 解法比較

| 寫法 | 判斷依據 | 特點 |
|---|---|---|
| 與 `nums[r]` 比較、`r = m` | 第一個 `≤ last` 的位置 | 最簡潔、無歧義 |
| 閉區間 + 記錄答案 | 區間是否已有序 | 直觀但分支多 |

## 知識遷移

- **在「非有序」資料上二分**：關鍵是找出一個單調的判定。旋轉陣列的判定是「屬於哪一段」。
- **有重複元素時**（LeetCode 154）：`nums[m] == nums[r]` 時無法判斷段別，只能 `r −= 1`，最壞退化為 O(n)。這說明「元素互異」是保證對數時間的必要條件。
- **相關題目**
  - [[0033]]：在旋轉陣列中找特定值——可先用本題找到旋轉點，再在正確的段二分；或一次二分中判斷哪半邊有序。
  - [[0704]]：第一個 True 模板。
  - 尋找峰值（LeetCode 162）：同樣在非有序陣列上，用「`nums[m] < nums[m+1]`」作為往右走的依據。

```python test
s = Solution()
assert s.findMin([3,4,5,1,2]) == 1
assert s.findMin([4,5,6,7,0,1,2]) == 0
assert s.findMin([11,13,15,17]) == 11
assert s.findMin([1]) == 1
assert s.findMin([2,1]) == 1
for n in range(1, 10):
    base = list(range(10, 10 + n))
    for k in range(n):
        assert s.findMin(base[k:] + base[:k]) == 10
```
