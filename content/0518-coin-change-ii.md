---
summary: 計算「組合數」必須讓每個組合只以一種順序被數到：外層遍歷硬幣、內層遍歷金額，相當於規定硬幣按種類順序使用。內外層對調會變成數「排列」。
tags: [dynamic programming, unbounded knapsack, counting, combinations vs permutations]
---

## 題目本質

硬幣面額 `coins`（每種無限多枚、面額互異），求湊出 `amount` 的**組合數**（`1+2` 與 `2+1` 視為同一種）。

- `1 ≤ len(coins) ≤ 300`，`1 ≤ coins[i] ≤ 5000`，`0 ≤ amount ≤ 5000`，答案在 32 位元範圍內
- `amount=5, coins=[1,2,5] → 4`（5、2+2+1、2+1+1+1、1+1+1+1+1）；`amount=3, coins=[2] → 0`；`amount=0 → 1`

## 解法探索

### 直接改 [[0322]] 會出錯

[[0322]] 的轉移是 `dp[a] = 1 + min(dp[a − c])`——以「最後一枚硬幣是哪個」分類。把 min 換成加總：`dp[a] = Σ dp[a − c]`，數到的是什麼？

`a = 3, coins = [1, 2]`：最後一枚是 1 → `dp[2]`（包含 1+1、2），最後一枚是 2 → `dp[1]`（包含 1）。得到 `1+1+1、2+1、1+2`，共 3——**`2+1` 與 `1+2` 被當成不同的**。這數的是**排列**（LeetCode 377 Combination Sum IV 正是這個）。

### 讓每個組合只有一種順序

去重的方法與 [[0039]] 相同：**規定硬幣必須按種類順序使用**（先決定用幾枚第一種，再決定用幾枚第二種……）。

> [!key]
> `dp[i][a]` = 只用前 i 種硬幣湊出 a 的組合數。對第 i 種硬幣 c：
> - 不再用 c：`dp[i−1][a]`；
> - 至少再用一枚 c：`dp[i][a − c]`（仍可以繼續用 c）。
>
> `dp[i][a] = dp[i−1][a] + dp[i][a − c]`。

壓成一維：外層遍歷硬幣、內層金額**正序**（正序允許同一硬幣重複使用——完全背包）。

### 解法一：一維 DP，外層硬幣（核心解法）

```python solution title="完全背包計數 O(k · amount)"
class Solution:
    def change(self, amount: int, coins: List[int]) -> int:
        dp = [1] + [0] * amount                   # 湊出 0 有一種方式：什麼都不選
        for c in coins:                           # 外層硬幣：固定使用順序 → 組合
            for a in range(c, amount + 1):        # 正序：同一種硬幣可重複
                dp[a] += dp[a - c]
        return dp[amount]
```

#### 為什麼外層硬幣就能保證是組合

處理到第 i 種硬幣時，`dp[a]` 只包含使用前 i 種硬幣的組合。加入第 i 種的方案時，它總是「附加在」只用前 i 種的方案之後，所以每個組合中，硬幣種類的出現順序都是固定的（依 coins 的順序），不會有順序不同的重複。

對照：若外層是金額、內層是硬幣，每個金額都從所有硬幣轉移，最後一枚可以是任何種類——數的是排列。

時間 O(k · amount) = 1.5×10⁶，空間 O(amount)。

### 解法二：二維 DP（補充寫法）

```python solution title="二維 DP"
class Solution:
    def change(self, amount: int, coins: List[int]) -> int:
        k = len(coins)
        dp = [[0] * (amount + 1) for _ in range(k + 1)]
        for i in range(k + 1):
            dp[i][0] = 1
        for i in range(1, k + 1):
            c = coins[i - 1]
            for a in range(1, amount + 1):
                dp[i][a] = dp[i - 1][a] + (dp[i][a - c] if a >= c else 0)
        return dp[k][amount]
```

直接對應推導，有助於理解一維版本中 `dp[a]` 在更新前後分別代表 `dp[i−1][a]` 與 `dp[i][a]`。

## 解法比較

| 迴圈順序 | 內層方向 | 數的是 |
|---|---|---|
| 外硬幣、內金額 | 正序 | 組合（本題） |
| 外金額、內硬幣 | — | 排列（LeetCode 377） |
| 外物品、內容量 | **倒序** | 0/1 背包（每物品一次，[[0416]]、[[0494]]） |

## 知識遷移

- **計數時，列舉方式必須讓每個對象恰被數一次**：組合 → 固定物品順序。[[0039]] 回溯中的 `start` 參數是同一個想法的搜尋版本。
- **背包家族**：[[0322]]（完全背包最小值）、[[0416]]（0/1 可行性）、[[0494]]（0/1 計數）。
- **相關題目**：[[0070]]（每次 1 或 2 步的「排列」計數）、[[0039]]。

```python test
s = Solution()
assert s.change(5, [1,2,5]) == 4
assert s.change(3, [2]) == 0
assert s.change(10, [10]) == 1
assert s.change(0, [7]) == 1
assert s.change(500, [3,5,7,8,9,10,11]) == 35502874
random.seed(163)
for _ in range(100):
    coins = random.sample(range(1, 10), random.randint(1, 4)); amt = random.randint(0, 25)
    @lru_cache(None)
    def ways(i, a):
        if a == 0: return 1
        if i == len(coins) or a < 0: return 0
        return ways(i, a - coins[i]) + ways(i + 1, a)
    assert s.change(amt, coins) == ways(0, amt)
```
