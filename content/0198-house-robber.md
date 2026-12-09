---
summary: 對第 i 間房子只有兩種選擇：不搶（答案同前 i−1 間）、搶（不能動第 i−1 間，答案為前 i−2 間 + nums[i]），取較大者；只依賴前兩項。
tags: [dynamic programming, take or skip, rolling variables]
---

## 題目本質

一排房子，`nums[i]` 是第 i 間的金額。**不能搶相鄰的兩間**，求能搶到的最大金額。

- `1 ≤ n ≤ 100`，`0 ≤ nums[i] ≤ 400`
- `[1,2,3,1] → 4`（1 + 3）；`[2,7,9,3,1] → 12`（2 + 9 + 1）

## 解法探索

### 貪婪為什麼不行

「每次挑最大的、避開它的鄰居」：`[2,3,2]` 會挑 3 得到 3，但 2+2 = 4 更好。「搶所有奇數位或偶數位」：`[2,1,1,2]` 兩者都是 3，但 2+2 = 4（間隔兩間）。局部選擇會影響之後的可行性，需要 DP。

### 對最後一間做決策

> [!key]
> `dp[i]` = 只考慮前 i+1 間（索引 0..i）時的最大金額。對第 i 間：
> - **不搶**：`dp[i−1]`；
> - **搶**：第 i−1 間不能搶，`dp[i−2] + nums[i]`。
>
> `dp[i] = max(dp[i−1], dp[i−2] + nums[i])`。

這是「**選或不選**」型 DP 的原型：每個元素的決策只受到前面有限個元素的影響。

### 解法一：滾動變數（核心解法）

```python solution title="DP O(1) 空間"
class Solution:
    def rob(self, nums: List[int]) -> int:
        prev2 = prev1 = 0                       # dp[i-2], dp[i-1]（虛擬的空前綴為 0）
        for x in nums:
            prev2, prev1 = prev1, max(prev1, prev2 + x)
        return prev1
```

用「空前綴」作為基底，省去 n = 1、n = 2 的特判。時間 O(n)，空間 O(1)。

### 解法二：兩個狀態（補充寫法：更顯式）

維護 `take`（搶了目前這間的最大值）與 `skip`（沒搶目前這間的最大值）：

- `take_new = skip + x`（搶這間，上一間必須沒搶）
- `skip_new = max(take, skip)`（不搶這間，上一間隨意）

```python solution title="take / skip 兩狀態"
class Solution:
    def rob(self, nums: List[int]) -> int:
        take, skip = 0, 0
        for x in nums:
            take, skip = skip + x, max(take, skip)
        return max(take, skip)
```

這種寫法在狀態更多時（例如 [[0309]] 的冷凍期）更容易擴展：**明確列出每個狀態的意義與轉移**。

### 過渡：記憶化遞迴

`best(i) = max(best(i+1), nums[i] + best(i+2))`，從前往後決策。思路相同，只是方向與實作方式不同。

## 知識遷移

- **選 / 不選 + 相鄰限制**：
  - [[0213]]：房子圍成環——首尾不能同時搶，拆成兩個線性問題。
  - 刪除並獲得點數（LeetCode 740）：把值轉成「房子」，選了 x 就不能選 x±1——轉化後就是本題。
  - 二元樹上的打家劫舍（LeetCode 337）：樹形 DP，每個節點回傳 (搶, 不搶) 兩個值。
- **狀態機思維**：[[0309]] 股票冷凍期的「持有 / 賣出 / 冷凍」就是 take/skip 的擴充。

```python test
s = Solution()
assert s.rob([1,2,3,1]) == 4
assert s.rob([2,7,9,3,1]) == 12
assert s.rob([2,1,1,2]) == 4
assert s.rob([5]) == 5
assert s.rob([0,0,0]) == 0
random.seed(107)
import itertools
for _ in range(200):
    a = [random.randint(0, 10) for _ in range(random.randint(1, 10))]
    best = 0
    for mask in range(1 << len(a)):
        if mask & (mask >> 1): continue
        best = max(best, sum(a[i] for i in range(len(a)) if mask >> i & 1))
    assert s.rob(a) == best
```
