---
summary: 以 i 結尾的最大子陣列和 = max(nums[i], 前一個的最大和 + nums[i])——前綴和若為負就丟棄重來（Kadane）。等價地：前綴和 P[j] − 最小前綴 P[i]。
tags: [Kadane, dynamic programming, greedy, prefix sum, divide and conquer]
---

## 題目本質

找出和最大的**非空連續子陣列**，回傳其和。

- `1 ≤ n ≤ 10⁵`，`-10⁴ ≤ nums[i] ≤ 10⁴`
- `[-2,1,-3,4,-1,2,1,-5,4] → 6`（[4,-1,2,1]）；`[1] → 1`；`[5,4,-1,7,8] → 23`
- 進階：用分治法解。

## 解法探索

### 固定結尾

所有子陣列有 O(n²) 個。和 [[0300]] 一樣，固定「最後一個元素」：

> [!key]
> `cur[i]` = 以 `nums[i]` 結尾的最大子陣列和。這個子陣列要嘛只有 `nums[i]` 自己，要嘛是「以 i−1 結尾的某個子陣列 + nums[i]」——而後者取最大的那個最好。
> `cur[i] = max(nums[i], cur[i−1] + nums[i])`，答案 `max(cur)`。

貪婪的解讀：**如果前面累積的和是負的，它只會拖累後面，乾脆丟掉重新開始。**（`cur[i−1] < 0` ⇔ `nums[i] > cur[i−1] + nums[i]`。）

### 解法一：Kadane（核心解法）

```python solution title="Kadane O(n) / O(1)"
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        cur = best = nums[0]
        for x in nums[1:]:
            cur = max(x, cur + x)          # 延續或重新開始
            best = max(best, cur)
        return best
```

**全為負數**：答案是最大的那個負數。`best` 初始化為 `nums[0]` 而非 0 就是為了這種情況。

時間 O(n)，空間 O(1)。

### 解法二：前綴和 − 最小前綴（補充解法）

子陣列 `nums[i..j]` 的和 = `P[j+1] − P[i]`（P 為前綴和）。固定右端 j，最佳左端是**之前最小的前綴和**——這正是 [[0121]] 買賣股票（最大差值）的形式。

```python solution title="前綴和"
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        prefix, min_prefix, best = 0, 0, float("-inf")
        for x in nums:
            prefix += x
            best = max(best, prefix - min_prefix)   # 以此為右端的最大和
            min_prefix = min(min_prefix, prefix)     # 更新後才納入候選左端（保證非空）
        return best
```

### 解法三：分治（補充解法：進階要求）

最大子陣列要嘛完全在左半、要嘛完全在右半、要嘛**跨越中點**。跨越中點的最大和 = 從中點往左的最大後綴和 + 往右的最大前綴和。

為了讓合併 O(1)，每段回傳四個值：總和、最大前綴和、最大後綴和、最大子陣列和。

```python solution title="分治（線段樹式合併）"
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        def solve(l, r):                          # 回傳 (總和, 最大前綴, 最大後綴, 最大子陣列)
            if l == r:
                x = nums[l]
                return x, x, x, x
            m = (l + r) // 2
            ls, lp, lsuf, lbest = solve(l, m)
            rs, rp, rsuf, rbest = solve(m + 1, r)
            return (ls + rs,
                    max(lp, ls + rp),
                    max(rsuf, rs + lsuf),
                    max(lbest, rbest, lsuf + rp))   # 跨越中點 = 左後綴 + 右前綴
        return solve(0, len(nums) - 1)[3]
```

時間 O(n)（每個節點 O(1) 合併），遞迴深度 O(log n)。它的價值在於這個「四元組」正是**線段樹**維護區間最大子陣列和的節點資訊，可支援單點修改後的區間查詢。

## 解法比較

| 解法 | 時間 | 視角 | 延伸 |
|---|---|---|---|
| Kadane | O(n) | 以 i 結尾的 DP / 負前綴丟棄 | 環狀、乘積版本 |
| 前綴和 | O(n) | 兩點差最大 | 子陣列和 = k 的計數 |
| 分治 | O(n) | 左 / 右 / 跨中點 | 線段樹區間查詢 |

## 知識遷移

- [[0152]]：乘積版本，負數翻轉大小 → 同時追蹤最大與最小。
- [[0121]]：兩點差最大 ⇔ 差分陣列的最大子陣列和。
- 環狀子陣列最大和（LeetCode 918）：`max(Kadane, total − 最小子陣列和)`（全負時特判）。
- [[0124]]：樹上的「負的一臂直接丟棄」與 Kadane 是同一個想法。
- 二維最大子矩陣和：固定上下邊界，把每行壓成一維再套 Kadane，O(m²n)。

```python test
s = Solution()
assert s.maxSubArray([-2,1,-3,4,-1,2,1,-5,4]) == 6
assert s.maxSubArray([1]) == 1
assert s.maxSubArray([5,4,-1,7,8]) == 23
assert s.maxSubArray([-3,-1,-2]) == -1
random.seed(197)
for _ in range(300):
    a = [random.randint(-6, 6) for _ in range(random.randint(1, 12))]
    exp = max(sum(a[i:j]) for i in range(len(a)) for j in range(i + 1, len(a) + 1))
    assert s.maxSubArray(a) == exp
```
