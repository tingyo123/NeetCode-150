---
summary: 二分搜尋的本質是維護「答案若存在必在 [l, r] 內」的不變量，每次比較中點就排除一半；邊界寫法由區間定義（閉或半開）唯一決定。
tags: [binary search, invariant, lower bound]
---

## 題目本質

在**升序、元素互異**的陣列 `nums` 中搜尋 `target`，存在回傳索引，否則回傳 −1。必須 O(log n)。

- `1 ≤ n ≤ 10⁴`
- `nums=[-1,0,3,5,9,12], target=9 → 4`；`target=2 → -1`

## 解法探索

### 為什麼能折半

有序陣列中，任取中點 `m` 與 target 比較：
- `nums[m] < target` → `m` 與其左側全部 `< target`，**整個左半不可能是答案**。
- `nums[m] > target` → 右半全部排除。
- 相等 → 找到。

每次比較排除一半，log₂(10⁴) ≈ 14 次即可。

### 二分搜尋最容易錯的地方：邊界

錯誤幾乎都來自「區間定義」與「更新方式」不一致。先決定區間的意義，其餘全部由它推導：

> [!key]
> **閉區間 `[l, r]`**：候選範圍包含 l 與 r → 迴圈條件 `l <= r`（區間非空），排除 m 時用 `l = m + 1` / `r = m − 1`。
> **半開區間 `[l, r)`**：r 不是候選 → 條件 `l < r`，右邊界更新為 `r = m`（m 已檢查、r 本來就不含）。

### 解法一：閉區間（核心解法）

```python solution title="閉區間 [l, r]"
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums) - 1          # 不變量：若 target 存在，其索引在 [l, r]
        while l <= r:                    # 區間非空
            m = (l + r) // 2
            if nums[m] == target:
                return m
            if nums[m] < target:
                l = m + 1                # m 及左側都 < target
            else:
                r = m - 1                # m 及右側都 > target
        return -1
```

**Python 的 `(l + r) // 2` 不會溢位**；在 C++/Java 中慣用 `l + (r − l) / 2` 避免整數溢位。

### 解法二：下界（lower bound）寫法（核心解法：更通用的形式）

把問題改成「找第一個 `nums[i] >= target` 的位置」——這個版本**不需要元素互異、不需要相等時特判**，是後續各種「二分答案」題的基礎。

```python solution title="半開區間 lower bound"
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        l, r = 0, len(nums)              # [l, r)；答案（第一個 >= target）在 [l, n]
        while l < r:
            m = (l + r) // 2
            if nums[m] < target:
                l = m + 1                # m 不是答案
            else:
                r = m                    # m 可能是答案，保留
        return l if l < len(nums) and nums[l] == target else -1
```

#### 為什麼一定會終止

`l < r` 時 `m = (l + r) // 2` 滿足 `l ≤ m < r`，所以 `l = m + 1` 或 `r = m` 都會嚴格縮小區間。若寫成 `l = m`，在 `r = l + 1` 時 m = l，區間不縮小 → 無窮迴圈。這是二分最常見的 bug。

標準函式庫：`bisect.bisect_left(nums, target)` 就是這個 lower bound。

#### 複雜度

時間 O(log n)，空間 O(1)。

### 過渡：線性搜尋

O(n)，忽略了有序這個結構。

## 解法比較

| 寫法 | 迴圈條件 | 更新 | 回傳 | 適用 |
|---|---|---|---|---|
| 閉區間 | `l <= r` | `l=m+1`, `r=m−1` | 相等時回傳 | 精確查找 |
| 半開 lower bound | `l < r` | `l=m+1`, `r=m` | 迴圈結束的 `l` | 第一個滿足條件的位置、二分答案 |

## 知識遷移

**通用思維：二分搜尋 = 在單調的布林函數上找分界點**。只要能定義 `ok(x)`，使得它在某點之前全為 False、之後全為 True，就能二分找到第一個 True。這比「在有序陣列找值」廣泛得多：

```python title="二分找第一個 True（通用模板）"
def first_true(lo, hi, ok):      # 搜尋範圍 [lo, hi)，若全 False 回傳 hi
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```

**相關題目**
- [[0074]]：二維矩陣攤平成一維後二分。
- [[0875]]：二分「答案」（吃香蕉速度），`ok(k)` = 速度 k 是否來得及。
- [[0153]]、[[0033]]：陣列只是「部分有序」，需要重新找出可判斷的單調性質。
- [[0981]]：找「≤ timestamp 的最後一個」，即 upper bound − 1。
- [[0004]]：在「切割位置」上二分。

```python test
s = Solution()
assert s.search([-1,0,3,5,9,12], 9) == 4
assert s.search([-1,0,3,5,9,12], 2) == -1
assert s.search([5], 5) == 0
assert s.search([5], -5) == -1
assert s.search([1,3], 3) == 1
assert s.search([1,3], 4) == -1
for n in range(1, 12):
    a = list(range(0, 2 * n, 2))
    for t in range(-1, 2 * n + 1):
        assert s.search(a, t) == (a.index(t) if t in a else -1)
```
