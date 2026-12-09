---
summary: 乘以負數會讓最大變最小、最小變最大；所以以 i 結尾的子陣列要同時追蹤最大積與最小積，兩者都從 {x, x·前最大, x·前最小} 中產生。
tags: [dynamic programming, Kadane, sign flip, prefix product]
---

## 題目本質

找出乘積最大的**非空連續**子陣列，回傳該乘積。

- `1 ≤ n ≤ 2×10⁴`，`-10 ≤ nums[i] ≤ 10`，任何子陣列的乘積都在 32 位元範圍內
- `[2,3,-2,4] → 6`（[2,3]）；`[-2,0,-1] → 0`；`[-2,3,-4] → 24`（整段）

## 解法探索

### Kadane 為什麼不能直接套

最大子陣列**和**（[[0053]]）的 Kadane：`cur = max(x, cur + x)`——以 i 結尾的最佳值只由「以 i−1 結尾的最佳值」決定，因為加法保序：前面越大，加上 x 後越大。

乘法不保序：**乘以負數會把大小顛倒**。以 i−1 結尾的「最小」乘積（很負的數）乘上負的 x，可能變成最大的正數。`[-2, 3, -4]`：以 3 結尾的最大積是 3、最小積是 −6；乘上 −4，最大的是 `−6 × −4 = 24`，來自之前的**最小**值。

> [!key]
> 以 i 結尾的最大積與最小積，都只可能來自三個候選：`x`（重新開始）、`x × 前一個最大積`、`x × 前一個最小積`。同時維護兩個值即可。

### 解法一：同時追蹤最大與最小（核心解法）

```python solution title="雙狀態 Kadane O(n) / O(1)"
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        cur_max = cur_min = best = nums[0]
        for x in nums[1:]:
            cands = (x, x * cur_max, x * cur_min)
            cur_max, cur_min = max(cands), min(cands)   # 必須同時更新：都用舊值
            best = max(best, cur_max)
        return best
```

**同時更新的重要性**：若先更新 `cur_max` 再用它計算 `cur_min`，就混入了新值。元組賦值確保兩者都用舊值。

**0 的處理**：x = 0 時三個候選都是 0，cur_max = cur_min = 0；下一個元素的候選中有 `x` 本身，等於「從零之後重新開始」，自然處理了子陣列被 0 切斷的情況。

時間 O(n)，空間 O(1)。

### 解法二：前綴積與後綴積（補充解法）

觀察：在不含 0 的一段中，乘積的絕對值隨長度不減，所以最大乘積子陣列要嘛是整段（負數個數為偶數），要嘛是「去掉第一個負數及其左側」或「去掉最後一個負數及其右側」——前者是某個**後綴**，後者是某個**前綴**。遇到 0 就把累積積重設為 1（從零之後重新開始）。

```python solution title="前綴積 / 後綴積"
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        best = max(nums)                     # 處理單一元素（含 0）的情況
        pre = suf = 1
        n = len(nums)
        for i in range(n):
            pre = (pre or 1) * nums[i]       # 遇過 0 後從頭開始
            suf = (suf or 1) * nums[n - 1 - i]
            best = max(best, pre, suf)
        return best
```

這個解法更短，但正確性需要上面的論證；面試中解法一更容易說明清楚。

## 解法比較

| 解法 | 思維 | 優點 |
|---|---|---|
| 雙狀態 DP | 負數翻轉大小 → 追蹤兩端 | 可推廣到其他「符號敏感」的 DP |
| 前後綴積 | 去掉一端負數的結構分析 | 程式最短 |

## 知識遷移

- **需要多個狀態的原因**：當轉移會讓「最好」與「最差」互換時，兩者都要保留。打家劫舍的 take/skip（[[0198]]）、股票的持有/未持有（[[0309]]）是不同理由下的多狀態。
- 乘積為正數的最長子陣列（LeetCode 1567）：追蹤以 i 結尾、乘積為正 / 為負的最長長度——同樣因為負數翻轉符號。
- **相關題目**：[[0053]]（Kadane 原型）、[[0238]]（前後綴積）、[[0121]]。

```python test
s = Solution()
assert s.maxProduct([2,3,-2,4]) == 6
assert s.maxProduct([-2,0,-1]) == 0
assert s.maxProduct([-2,3,-4]) == 24
assert s.maxProduct([-2]) == -2
assert s.maxProduct([0,2]) == 2
assert s.maxProduct([-1,-2,-3,0]) == 6
random.seed(137)
for _ in range(300):
    a = [random.randint(-3, 3) for _ in range(random.randint(1, 10))]
    best = -10**9
    for i in range(len(a)):
        p = 1
        for j in range(i, len(a)):
            p *= a[j]; best = max(best, p)
    assert s.maxProduct(a) == best, a
```
