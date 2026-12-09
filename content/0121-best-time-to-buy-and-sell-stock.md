---
summary: 固定賣出日，最佳買入日一定是它之前的最低價；一次掃描維護「目前為止的最低價」即可。
tags: [prefix min, one pass, kadane]
---

## 題目本質

`prices[i]` 是第 i 天的股價。只能**買一次、之後賣一次**，求最大利潤；無法獲利回傳 0。

- `1 ≤ n ≤ 10⁵`，`0 ≤ prices[i] ≤ 10⁴`
- `[7,1,5,3,6,4] → 5`（第 2 天買 1、第 5 天賣 6）；`[7,6,4,3,1] → 0`
- 限制：賣出日必須**晚於**買入日。

## 解法探索

### 把「一對」變成「一個」

答案是 `max(prices[j] − prices[i])`，`i < j`——又是一個「配對」問題，暴力 O(n²)。

換個角度：**固定賣出日 j**，什麼買入日最好？顯然是 `prices[0..j−1]` 中的最小值。所以

> [!key]
> `best = max over j of (prices[j] − min(prices[0..j−1]))`

而「到目前為止的最小值」可以邊掃描邊維護（前綴最小值，[[0042]] 的前綴 max 同理），整題 O(n)。

### 解法一：一次掃描維護最低價（核心解法）

```python solution title="前綴最小值 O(n)"
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        lowest = prices[0]
        best = 0
        for p in prices[1:]:
            best = max(best, p - lowest)   # 以今天為賣出日
            lowest = min(lowest, p)        # 再把今天納入候選買入日
        return best
```

**順序很重要**：先用「之前的最低價」計算今天賣出的利潤，再更新最低價。若先更新，今天可能同時當買入日與賣出日——在本題剛好只會得到 0，不影響答案，但在有交易限制的變形中會出錯。

時間 O(n)，空間 O(1)。

### 解法二：滑動視窗 / 雙指標視角（補充解法）

NeetCode 將此題歸類為滑動視窗：`l` 是買入日、`r` 是賣出日。若 `prices[r] < prices[l]`，代表找到更低的買入點，`l` 直接跳到 `r`——因為任何以舊 `l` 買入的未來交易，改在 `r` 買入都會更好。

```python solution title="雙指標視角"
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        l, best = 0, 0
        for r in range(1, len(prices)):
            if prices[r] < prices[l]:
                l = r                      # 更低的買點淘汰舊買點
            else:
                best = max(best, prices[r] - prices[l])
        return best
```

與解法一完全等價（`prices[l]` 就是 `lowest`），但它強調了**淘汰論證**：舊的買入點被嚴格支配（dominated），可以永久丟棄。

### 解法三：差分 + 最大子陣列和（補充解法：連結 Kadane）

令 `d[i] = prices[i] − prices[i−1]`，則 `prices[j] − prices[i] = d[i+1] + … + d[j]`。最大利潤 = **差分陣列的最大子陣列和**（下限 0），即 [[0053]] 的 Kadane 演算法。

```python solution title="差分 + Kadane"
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        cur = best = 0
        for i in range(1, len(prices)):
            cur = max(0, cur + prices[i] - prices[i - 1])   # 以 i 結尾的最大區間和
            best = max(best, cur)
        return best
```

這個轉換揭示：**「兩點差的最大值」與「區間和的最大值」是同一個問題**。

## 解法比較

| 解法 | 思維模型 | 適合延伸到 |
|---|---|---|
| 前綴最小值 | 固定一端，另一端取最優 | 一般「max(a[j] − a[i]), i<j」 |
| 雙指標 | 被支配的候選可淘汰 | 滑動視窗類題目 |
| 差分 + Kadane | 兩點差 = 區間和 | 最大子陣列系列 |

三者時間都是 O(n)、空間 O(1)。

## 知識遷移

**通用思維：固定一端，維護另一端的最佳值**。這是把 O(n²) 配對降為 O(n) 的最常見手法之一，前提是「另一端的最佳值」能隨掃描增量更新。

**股票系列的演進**（狀態越多，越需要動態規劃）：
- 不限次數（LeetCode 122）：吃下每一段上漲，`sum(max(0, d[i]))`。
- 含冷凍期：[[0309]]，需要「持有 / 不持有 / 冷凍」三狀態 DP。
- 最多 k 次（LeetCode 188）：狀態加上交易次數。

**相關題目**：[[0053]]（Kadane）、[[0309]]、[[0042]]（前綴最值）、[[0003]]（滑動視窗的淘汰視角）。

```python test
s = Solution()
assert s.maxProfit([7,1,5,3,6,4]) == 5
assert s.maxProfit([7,6,4,3,1]) == 0
assert s.maxProfit([1]) == 0
assert s.maxProfit([2,4,1]) == 2
assert s.maxProfit([3,2,6,5,0,3]) == 4
import random
random.seed(2)
for _ in range(200):
    p = [random.randint(0, 20) for _ in range(random.randint(1, 12))]
    exp = max([0] + [p[j] - p[i] for i in range(len(p)) for j in range(i + 1, len(p))])
    assert s.maxProfit(p) == exp
```
