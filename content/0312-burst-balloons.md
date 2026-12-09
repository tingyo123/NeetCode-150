---
summary: 「先戳哪個」會改變鄰居、無法拆分；反過來枚舉區間 (l, r) 內「最後一個被戳」的氣球 k——它被戳時鄰居必然是 l 與 r，左右兩段互不影響，形成區間 DP。
tags: [interval DP, last operation, divide and conquer]
---

## 題目本質

`n` 個氣球，`nums[i]` 為數字。戳破氣球 i 獲得 `nums[left] × nums[i] × nums[right]` 枚硬幣，left、right 是**目前**與 i 相鄰的氣球（超出邊界視為數字 1 的虛擬氣球）。戳破後兩側變成相鄰。求戳破所有氣球的最大硬幣數。

- `1 ≤ n ≤ 300`，`0 ≤ nums[i] ≤ 100`
- `[3,1,5,8] → 167`：戳 1（3·1·5=15）→ 戳 5（3·5·8=120）→ 戳 3（1·3·8=24）→ 戳 8（1·8·1=8）

## 解法探索

### 「第一個戳誰」為什麼拆不開

若枚舉第一個戳的氣球 k，戳完後 k 的左右兩側變成相鄰——左半與右半的後續得分**互相依賴**（左半最右邊的氣球被戳時，它的右鄰居可能來自右半）。子問題無法獨立，暴力是 O(n!)。

### 反過來：最後一個戳誰

在開區間 `(l, r)` 中（l、r 本身不戳，作為邊界），考慮**最後一個**被戳的氣球 k：

- 在 k 被戳之前，`(l, k)` 與 `(k, r)` 中的氣球都已經戳完，而 k 一直存在，把兩側**隔開**——兩段的得分互不影響。
- k 被戳時，它的鄰居必然是 l 與 r（中間都已戳完）。

> [!key]
> 在兩端補上虛擬氣球 1：`a = [1] + nums + [1]`。
> `dp[l][r]` = 戳完開區間 `(l, r)` 內所有氣球的最大得分。
> `dp[l][r] = max over l < k < r of (dp[l][k] + a[l]·a[k]·a[r] + dp[k][r])`
> 基底：`r = l + 1` 時區間內沒有氣球，dp = 0。答案 `dp[0][n+1]`。

這是**區間 DP**：大區間依賴小區間，按區間長度遞增計算。

### 解法一：區間 DP（核心解法）

```python solution title="區間 DP O(n³)"
class Solution:
    def maxCoins(self, nums: List[int]) -> int:
        a = [1] + nums + [1]
        n = len(a)
        dp = [[0] * n for _ in range(n)]
        for length in range(2, n):                    # 開區間 (l, r) 的 r - l
            for l in range(0, n - length):
                r = l + length
                best = 0
                al_ar = a[l] * a[r]
                for k in range(l + 1, r):            # k 是區間內最後一個被戳的
                    v = dp[l][k] + al_ar * a[k] + dp[k][r]
                    if v > best:
                        best = v
                dp[l][r] = best
        return dp[0][n - 1]
```

時間 O(n³) ≈ 2.7×10⁷（n = 300），在 Python 中需要盡量精簡內層迴圈；空間 O(n²)。

### 解法二：記憶化遞迴（補充解法）

```python solution title="記憶化遞迴"
class Solution:
    def maxCoins(self, nums: List[int]) -> int:
        a = [1] + [x for x in nums if x > 0] + [1]  # 0 的氣球得分必為 0，可先移除（剪枝）
        n = len(a)

        @lru_cache(maxsize=None)
        def best(l, r):
            if r - l < 2:
                return 0
            return max(best(l, k) + a[l] * a[k] * a[r] + best(k, r) for k in range(l + 1, r))

        return best(0, n - 1)
```

**移除 0 的正確性**：數字為 0 的氣球，戳它得 0 分；它作為鄰居時會讓別人的得分變 0。最佳策略總是先戳掉所有 0（不影響其他氣球的相對位置與得分），所以可以直接刪除。

## 知識遷移

**「最後一步」逆向思考**：當「第一步」會破壞子問題的獨立性時，改為枚舉「最後一步」——最後一個操作之前，它把問題切成獨立的兩半。

**區間 DP 家族**（`dp[l][r]` 由所有切分點 k 合併）：
- 矩陣鏈乘法、合併石頭（LeetCode 1000）、多邊形三角剖分的最低分（LeetCode 1039）。
- 切棍子的最小成本（LeetCode 1547）：與本題幾乎相同的結構。
- [[0005]]、[[0647]]：較簡單的區間 DP（只依賴 `dp[l+1][r−1]`）。
- 奇怪的印表機（LeetCode 664）。

```python test
s = Solution()
assert s.maxCoins([3,1,5,8]) == 167
assert s.maxCoins([1,5]) == 10
assert s.maxCoins([7]) == 7
assert s.maxCoins([0,0,0]) == 0
assert s.maxCoins([9,76,64,21]) == 116718
random.seed(191)
import itertools
for _ in range(100):
    a = [random.randint(0, 5) for _ in range(random.randint(1, 6))]
    best = 0
    for perm in itertools.permutations(range(len(a))):
        alive = list(range(len(a))); tot = 0
        for i in perm:
            p = alive.index(i)
            L = a[alive[p - 1]] if p > 0 else 1
            R = a[alive[p + 1]] if p + 1 < len(alive) else 1
            tot += L * a[i] * R; alive.pop(p)
        best = max(best, tot)
    assert s.maxCoins(a) == best
```
