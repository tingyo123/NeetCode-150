---
summary: 每個數前面放 + 或 −，等價於把數分成正集合 P 與負集合 N；由 P − N = target 與 P + N = total 得 P = (total + target)/2，問題化為「子集和為 P 的方法數」——0/1 背包計數。
tags: [dynamic programming, 0/1 knapsack, subset sum, counting, math transform]
---

## 題目本質

對陣列 `nums` 的每個數前面加上 `+` 或 `−`，串成一個運算式。求運算結果等於 `target` 的不同運算式數量。

- `1 ≤ n ≤ 20`，`0 ≤ nums[i] ≤ 1000`，`sum(nums) ≤ 1000`，`|target| ≤ 1000`
- `nums=[1,1,1,1,1], target=3 → 5`；`nums=[1], target=1 → 1`

## 解法探索

### 直接搜尋

每個數兩種符號，2²⁰ ≈ 10⁶ 種，暴力回溯其實可以通過。但很多子問題重複：「處理到第 i 個數、目前和為 s」之後的方法數，與之前怎麼得到 s 無關。

### 解法一：以 (索引, 目前和) 為狀態的 DP（核心解法）

> `ways[i][s]` = 用前 i 個數得到和 s 的方法數；`ways[i+1][s ± x] += ways[i][s]`。

和的範圍是 `[−total, total]`，狀態數 n × (2·total + 1) ≈ 4×10⁴。用字典只記錄實際出現的和：

```python solution title="可達和計數（字典）"
class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        ways = Counter({0: 1})
        for x in nums:
            nxt = Counter()
            for s, c in ways.items():
                nxt[s + x] += c
                nxt[s - x] += c
            ways = nxt
        return ways[target]
```

時間 O(n · total)，空間 O(total)。這個版本最直接，不需要任何數學轉換。

### 解法二：轉換成子集和計數（核心解法）

#### 思路推導

設加 `+` 的數構成集合 P（和為 `p`）、加 `−` 的構成 N（和為 `q`）：

```
p − q = target
p + q = total
⇒ p = (total + target) / 2
```

> [!key]
> 每個合法運算式 ⇔ 一個和為 `(total + target)/2` 的子集。若 `total + target` 為奇數或 `|target| > total`，答案為 0。

問題化為「**選出若干數使和為 p，有幾種選法**」——0/1 背包計數（與 [[0416]] 相同的結構，只是可行性改為計數）。

```python solution title="0/1 背包計數"
class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        total = sum(nums)
        if abs(target) > total or (total + target) % 2:
            return 0
        p = (total + target) // 2
        dp = [1] + [0] * p                         # dp[s] = 和為 s 的子集數
        for x in nums:
            for s in range(p, x - 1, -1):          # 倒序：每個數只用一次
                dp[s] += dp[s - x]
        return dp[p]
```

**0 的處理**：`nums` 可能含 0，`+0` 與 `−0` 視為兩種運算式。在背包中，0 會讓 `dp[s] += dp[s]`（每個 s 的方法數翻倍）——正好對應「0 放進 P 或 N 兩種選擇」，不需特判。注意倒序迴圈的下界 `x − 1 = −1`，s 會一路到 0，`dp[0]` 也正確翻倍。

時間 O(n · p)，空間 O(p)。比解法一少了一半的狀態，也沒有負數索引的問題。

### 過渡解法：記憶化回溯

```python solution title="記憶化回溯"
class Solution:
    def findTargetSumWays(self, nums: List[int], target: int) -> int:
        @lru_cache(maxsize=None)
        def dfs(i, s):
            if i == len(nums):
                return 1 if s == target else 0
            return dfs(i + 1, s + nums[i]) + dfs(i + 1, s - nums[i])
        return dfs(0, 0)
```

狀態 `(i, s)` 與解法一相同，只是自頂向下。

## 解法比較

| 解法 | 狀態 | 時間 |
|---|---|---|
| 暴力回溯 | — | O(2ⁿ) |
| 記憶化 / 字典 DP | (i, 目前和) | O(n · total) |
| 子集和背包 | (i, 正集合和) | O(n · p) |

## 知識遷移

- **代數轉換化簡問題**：把「符號分配」轉成「子集劃分」，再轉成已知的背包問題。看到「每個元素二選一（加/減、放左/放右）」時，思考能否化為子集和。
- **背包計數的方向**：0/1 背包倒序、完全背包正序（[[0518]]）。
- **相關題目**：[[0416]]（子集和可行性）、[[0518]]、最後一塊石頭 II（LeetCode 1049）。

```python test
s = Solution()
assert s.findTargetSumWays([1,1,1,1,1], 3) == 5
assert s.findTargetSumWays([1], 1) == 1
assert s.findTargetSumWays([1], 2) == 0
assert s.findTargetSumWays([0,0,0,0,0,0,0,0,1], 1) == 256
assert s.findTargetSumWays([100], -200) == 0
assert s.findTargetSumWays([7,9,3,8,0,2,4,8,3,9], 0) == 0
random.seed(167)
import itertools
for _ in range(150):
    a = [random.randint(0, 5) for _ in range(random.randint(1, 8))]; t = random.randint(-10, 10)
    exp = sum(1 for signs in itertools.product((1, -1), repeat=len(a)) if sum(x * g for x, g in zip(a, signs)) == t)
    assert s.findTargetSumWays(a, t) == exp
```
