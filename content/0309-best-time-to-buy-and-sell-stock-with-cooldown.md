---
summary: 每天結束時處於三種狀態之一：持有股票、今天剛賣出（明天冷凍）、空手且可買；寫出狀態間的轉移，就是一個三狀態的狀態機 DP。
tags: [dynamic programming, state machine, stock]
---

## 題目本質

`prices[i]` 為第 i 天股價。可以**不限次數**交易，但：

- 同時最多持有一股（再買之前必須先賣）；
- **賣出後的隔天不能買入**（冷凍期一天）。

求最大利潤。

- `1 ≤ n ≤ 5000`
- `[1,2,3,0,2] → 3`（買 1、賣 2、冷凍、買 0、賣 2）

## 解法探索

### 為什麼需要「狀態」

[[0121]] 只交易一次，記住最低價即可。不限次數但無冷凍期時（LeetCode 122），吃下所有上漲段即可。加上冷凍期後，今天能否買入取決於**昨天有沒有賣出**——「前 i 天的最大利潤」這個單一數字不足以決定未來的選擇，還需要知道當前處於什麼**狀態**。

### 列出狀態與轉移

每天結束時，處於以下三種狀態之一（各自記錄該狀態下的最大利潤）：

- `hold`：手上持有股票；
- `sold`：今天剛賣出（明天是冷凍期）；
- `rest`：手上沒有股票，且今天沒有賣出（明天可以買）。

```diagram title="狀態機（每天一次轉移）"
          買入 (−p)
   rest ─────────────→ hold ─┐
    ↑ ↺ 休息              ↺ 持有
    │                         │
    └──── 冷凍結束 ←── sold ←─┘ 賣出 (+p)
```

> [!key]
> - `hold' = max(hold, rest − p)`：繼續持有，或從可買狀態買入；
> - `sold' = hold + p`：今天賣出（必須昨天持有）；
> - `rest' = max(rest, sold)`：繼續空手，或冷凍期結束。
>
> 初始：`hold = −∞`（第 0 天前不可能持有）、`sold = −∞`、`rest = 0`。答案 `max(sold, rest)`。

冷凍期的約束完全體現在「`hold` 只能從 `rest` 轉移、不能從 `sold` 轉移」。

### 解法一：三狀態滾動 DP（核心解法）

```python solution title="狀態機 DP O(n) / O(1)"
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        hold, sold, rest = float("-inf"), float("-inf"), 0
        for p in prices:
            hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
        return max(sold, rest)
```

元組賦值保證三個新值都由**舊值**計算。時間 O(n)，空間 O(1)。

#### Dry Run（`[1,2,3,0,2]`）

| p | hold | sold | rest |
|---|---|---|---|
| 1 | −1 | −∞ | 0 |
| 2 | −1 | 1 | 0 |
| 3 | −1 | 2 | 1 |
| 0 | 1 | 2 | 2 |
| 2 | 1 | **3** | 2 |

### 解法二：記憶化搜尋（補充解法）

`dfs(i, holding)`：第 i 天、是否持有。持有時可以賣（賣了跳到 i+2，因為冷凍）或不動；未持有時可以買或不動。

```python solution title="記憶化搜尋"
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        n = len(prices)

        @lru_cache(maxsize=None)
        def dfs(i, holding):
            if i >= n:
                return 0
            skip = dfs(i + 1, holding)
            if holding:
                return max(skip, prices[i] + dfs(i + 2, False))   # 賣出後跳過冷凍日
            return max(skip, -prices[i] + dfs(i + 1, True))

        return dfs(0, False)
```

把冷凍期寫成「賣出後跳兩天」，狀態從三個減為兩個。n = 5000 時遞迴深度可達 5000，LeetCode 環境可接受。

## 知識遷移

**股票系列 = 狀態機 DP**：狀態是「是否持有 + 其他限制」，每天依規則轉移。

| 題目 | 額外狀態 / 約束 |
|---|---|
| [[0121]] 一次交易 | 只能買一次：`hold = max(hold, −p)` |
| LeetCode 122 不限次數 | hold / free 兩狀態 |
| 本題 冷凍期 | 多一個 sold 狀態 |
| LeetCode 714 手續費 | 賣出時扣費 |
| LeetCode 123 / 188 最多 k 次 | 狀態加上已完成的交易次數 |

**狀態機 DP 的寫法**：先畫出狀態與轉移箭頭，每個箭頭對應轉移式中的一項。[[0198]] 的 take/skip 也是兩狀態的狀態機。

```python test
s = Solution()
assert s.maxProfit([1,2,3,0,2]) == 3
assert s.maxProfit([1]) == 0
assert s.maxProfit([1,2,4]) == 3
assert s.maxProfit([2,1]) == 0
assert s.maxProfit([6,1,6,4,3,0,2]) == 7
random.seed(157)
def brute(p):
    @lru_cache(None)
    def f(i, h):
        if i >= len(p): return 0
        if h: return max(f(i + 1, True), p[i] + f(i + 2, False))
        return max(f(i + 1, False), -p[i] + f(i + 1, True))
    return f(0, False)
for _ in range(200):
    p = [random.randint(0, 8) for _ in range(random.randint(1, 10))]
    assert s.maxProfit(p) == brute(p)
```
