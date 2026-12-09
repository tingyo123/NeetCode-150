---
summary: 湊出金額 a 的最後一枚硬幣是某個 c，所以 dp[a] = 1 + min(dp[a − c])；貪婪（先用大面額）不保證最優。這是完全背包的最小值版本，也可看成 0..amount 上的 BFS 最短路。
tags: [dynamic programming, unbounded knapsack, BFS]
---

## 題目本質

硬幣面額 `coins`（每種**無限多枚**），求湊出 `amount` 的**最少硬幣數**；無法湊出回傳 −1。

- `1 ≤ len(coins) ≤ 12`，`1 ≤ coins[i] ≤ 2³¹ − 1`，`0 ≤ amount ≤ 10⁴`
- `coins=[1,2,5], amount=11 → 3`（5+5+1）；`coins=[2], amount=3 → -1`；`amount=0 → 0`

## 解法探索

### 貪婪為何失敗

「每次用最大的面額」：`coins=[1,3,4], amount=6`，貪婪得 4+1+1 = 3 枚，但 3+3 = 2 枚更少。貪婪只對特定面額系統（如 1、5、10、50）正確，一般情況需要搜尋所有可能。

### 以「最後一枚硬幣」分類

> [!key]
> 湊出 a 的最佳方案中，最後一枚硬幣是某個 c（c ≤ a），去掉它之後剩下的必然是湊出 `a − c` 的最佳方案（否則替換成更好的方案，整體會更好——**最優子結構**）。
> `dp[a] = 1 + min over c of dp[a − c]`，`dp[0] = 0`；無法湊出則為 ∞。

這與 [[0070]] 的「最後一步」完全同構：每次可以「爬」c 階，求最少步數到達 amount。

### 解法一：自底向上 DP（核心解法）

```python solution title="完全背包 DP O(amount · k)"
class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        INF = amount + 1                            # 任何合法答案都 <= amount（全用 1 元）
        dp = [0] + [INF] * amount
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and dp[a - c] + 1 < dp[a]:
                    dp[a] = dp[a - c] + 1
        return dp[amount] if dp[amount] != INF else -1
```

**用 `amount + 1` 當無限大**：答案最多是 amount（若有面額 1），所以 amount + 1 必然「不可能」，又不會像 `float('inf')` 那樣混入浮點運算。

時間 O(amount · k)，k = 硬幣種類數；空間 O(amount)。

### 解法二：BFS 最短路（補充解法）

把金額 0..amount 看成節點，從 a 到 a + c 有一條邊。最少硬幣數 = 從 0 到 amount 的**最短路徑邊數**，無權圖用 BFS（[[0127]]）。BFS 第一次到達 amount 就是答案，常常不需要算完所有金額。

```python solution title="BFS 分層"
class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        if amount == 0:
            return 0
        seen = {0}
        frontier = [0]
        steps = 0
        while frontier:
            steps += 1
            nxt = []
            for a in frontier:
                for c in coins:
                    b = a + c
                    if b == amount:
                        return steps
                    if b < amount and b not in seen:
                        seen.add(b)
                        nxt.append(b)
            frontier = nxt
        return -1
```

### 解法三：記憶化遞迴（過渡解法）

`best(a) = 1 + min(best(a − c))`，加上 `lru_cache`。與解法一等價，只是自頂向下；amount = 10⁴ 時遞迴深度可能超過預設上限，需要調整。

## 解法比較

| 解法 | 時間 | 特點 |
|---|---|---|
| 貪婪 | O(k log k) | 一般情況不正確 |
| 暴力遞迴 | 指數 | 重疊子問題 |
| DP | O(amount · k) | 標準解 |
| BFS | O(amount · k) 最壞 | 可提早結束；揭示「最短路」視角 |

## 知識遷移

**背包問題家族**：

| 題目 | 物品使用次數 | 求什麼 | 迴圈順序 |
|---|---|---|---|
| 本題 | 無限 | 最小數量 | 金額或物品在外皆可 |
| [[0518]] | 無限 | 組合數 | **物品在外**（避免排列重複） |
| [[0416]] | 一次 | 可行性 | 物品在外、金額**倒序** |
| [[0494]] | 一次 | 方法數 | 物品在外、金額倒序 |

- **求最佳值時迴圈順序不影響正確性**（min 不在乎順序），求**組合數**時則必須固定物品順序。
- 完全平方數（LeetCode 279）：硬幣 = 所有完全平方數，完全相同的 DP。
- [[0300]]、[[0139]]：同為「由所有可能的前一個狀態轉移」的一維 DP。

```python test
s = Solution()
assert s.coinChange([1,2,5], 11) == 3
assert s.coinChange([2], 3) == -1
assert s.coinChange([1], 0) == 0
assert s.coinChange([1,3,4], 6) == 2
assert s.coinChange([186,419,83,408], 6249) == 20
assert s.coinChange([2147483647], 2) == -1
random.seed(131)
for _ in range(100):
    coins = random.sample(range(1, 15), random.randint(1, 4)); amt = random.randint(0, 40)
    best = {0: 0}
    for a in range(1, amt + 1):
        c = [best[a - x] + 1 for x in coins if x <= a and best.get(a - x) is not None]
        best[a] = min(c) if c else None
    exp = best[amt] if best[amt] is not None else -1
    assert s.coinChange(coins, amt) == exp
```
