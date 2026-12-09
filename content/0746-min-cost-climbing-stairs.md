---
summary: 到達第 i 階的最小成本 = min(從 i−1 跨一步, 從 i−2 跨兩步) 加上離開那一階的費用；頂端是「第 n 階」，起點可以是 0 或 1。
tags: [dynamic programming, min cost, rolling variables]
---

## 題目本質

`cost[i]` 是踩上第 i 階後、**離開它**所需支付的費用；支付後可以往上爬 1 或 2 階。可以從第 0 或第 1 階開始（起點不需付費），求到達**頂端**（越過最後一階，即「第 n 階」）的最小總成本。

- `2 ≤ n ≤ 1000`，`0 ≤ cost[i] ≤ 999`
- `[10,15,20] → 15`（從 1 開始，付 15 跨兩階到頂）；`[1,100,1,1,1,100,1,1,100,1] → 6`

## 解法探索

### 先釐清「頂端」與「付費時機」

這題最容易卡在定義上。頂端不是最後一階，而是它之後的位置 n；費用在**離開**某階時支付。把位置畫出來：

```diagram title="cost = [10, 15, 20]"
位置:   0    1    2   | 3（頂端）
cost:  10   15   20   |
```

### 狀態與轉移

延續 [[0070]] 的「最後一步」思路：

> [!key]
> `dp[i]` = 到達位置 i（尚未支付 cost[i]）的最小成本。
> 到達 i 的最後一步來自 i−1（支付 cost[i−1]）或 i−2（支付 cost[i−2]）：
> `dp[i] = min(dp[i−1] + cost[i−1], dp[i−2] + cost[i−2])`
> 基底：`dp[0] = dp[1] = 0`（可以免費站在這兩階）。答案 `dp[n]`。

計數問題用加總（[[0070]]），最佳化問題用 min/max——分類方式相同，只是合併方式不同。

### 解法一：自底向上 + 滾動變數（核心解法）

```python solution title="DP O(1) 空間"
class Solution:
    def minCostClimbingStairs(self, cost: List[int]) -> int:
        a = b = 0                                   # dp[i-2], dp[i-1]
        for i in range(2, len(cost) + 1):
            a, b = b, min(b + cost[i - 1], a + cost[i - 2])
        return b
```

時間 O(n)，空間 O(1)。

### 解法二：另一種狀態定義（補充解法）

令 `f[i]` = 「踩上第 i 階並**支付** cost[i]」為止的最小成本：`f[i] = cost[i] + min(f[i−1], f[i−2])`，答案 `min(f[n−1], f[n−2])`（從最後兩階之一跨到頂）。也可以原地修改 cost 陣列（從右往左或從左往右）。

```python solution title="狀態含本階費用"
class Solution:
    def minCostClimbingStairs(self, cost: List[int]) -> int:
        f = cost[:]
        for i in range(2, len(f)):
            f[i] += min(f[i - 1], f[i - 2])
        return min(f[-1], f[-2])
```

兩種定義都正確——**狀態定義的不同會改變轉移式與答案的取法**。寫 DP 時先用一句話精確寫下 `dp[i]` 的意義，能避免大多數邊界錯誤。

## 知識遷移

- **計數 → 最佳化**：轉移的分類相同，`+` 換成 `min`/`max`。[[0070]] → 本題；[[0518]]（計數）→ [[0322]]（最少硬幣）。
- **狀態定義影響邊界**：「到達 i（未付費）」vs.「站在 i 並付費」。[[0198]] 也有「考慮前 i 間」與「以第 i 間結尾」兩種定義。
- 青蛙跳 / 最小跳躍成本（可跳 1..k 步）：`dp[i] = min(dp[i−j] + …)`，k 大時用單調佇列（[[0239]]）加速。

```python test
s = Solution()
assert s.minCostClimbingStairs([10,15,20]) == 15
assert s.minCostClimbingStairs([1,100,1,1,1,100,1,1,100,1]) == 6
assert s.minCostClimbingStairs([0,0]) == 0
assert s.minCostClimbingStairs([5,3]) == 3
assert s.minCostClimbingStairs([0,2,2,1]) == 2
```
