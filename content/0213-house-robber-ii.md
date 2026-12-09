---
summary: 環狀只多了一個約束：首尾不能同時搶。分成「不搶最後一間」與「不搶第一間」兩種情況，各自是線性的 House Robber，取較大者。
tags: [dynamic programming, circular, case split]
---

## 題目本質

與 [[0198]] 相同，但房子**圍成一圈**：第一間與最後一間相鄰。求不搶相鄰房子時的最大金額。

- `1 ≤ n ≤ 100`，`0 ≤ nums[i] ≤ 1000`
- `[2,3,2] → 3`（不能同時搶首尾的 2）；`[1,2,3,1] → 4`；`[1,2,3] → 3`

## 解法探索

### 環帶來的困難

線性 DP 依賴「從左到右，每個決策只受前面影響」。環狀時，第一間的決策也會影響最後一間，打破了單向依賴。

### 拆掉環

首尾相鄰只產生一個額外的約束：**不能同時搶第 0 間與第 n−1 間**。所以最佳解必然屬於以下其中一類（可能同時屬於兩類）：

1. 沒搶第 n−1 間 → 問題等價於在 `nums[0 .. n−2]` 上做線性 House Robber；
2. 沒搶第 0 間 → 問題等價於在 `nums[1 .. n−1]` 上做線性 House Robber。

> [!key]
> 答案 = `max(rob_linear(nums[:-1]), rob_linear(nums[1:]))`。兩類涵蓋了所有合法方案，所以不會漏掉最佳解；而每個子問題的解在環上也合法（它不會同時包含首尾）。

**邊界**：n = 1 時兩個切片都是空的，但唯一的房子本身可以搶——需要特判。

### 解法一：兩次線性 DP（核心解法）

```python solution title="拆成兩個線性問題"
class Solution:
    def rob(self, nums: List[int]) -> int:
        def linear(arr):
            prev2 = prev1 = 0
            for x in arr:
                prev2, prev1 = prev1, max(prev1, prev2 + x)
            return prev1

        if len(nums) == 1:
            return nums[0]
        return max(linear(nums[:-1]), linear(nums[1:]))
```

時間 O(n)，空間 O(n)（切片）；改傳索引區間可做到 O(1)。

### 補充：為什麼不需要「首尾都不搶」的第三種情況

「首尾都不搶」的方案同時屬於情況 1 和 2，已被涵蓋。分類只要求**涵蓋所有情況**，不要求互斥——求最大值時重複計算無害（計數問題則必須互斥，否則會重複計數）。

## 知識遷移

**環狀問題的通用拆法**：找出「環」所帶來的那個額外約束，按它分情況，把每種情況化為線性問題。

- 環狀子陣列的最大和（LeetCode 918）：最大和要嘛不跨越首尾（普通 Kadane，[[0053]]），要嘛跨越首尾（= 總和 − 中間的最小子陣列和）。
- [[0134]]：環狀加油站，用「總量是否足夠 + 找起點」的方式處理環。
- 另一種處理環的方法是**陣列複製一倍**（下一個更大元素 II，LeetCode 503），適用於「繞一圈找答案」的情況。

```python test
s = Solution()
assert s.rob([2,3,2]) == 3
assert s.rob([1,2,3,1]) == 4
assert s.rob([1,2,3]) == 3
assert s.rob([5]) == 5
assert s.rob([1,2]) == 2
assert s.rob([200,3,140,20,10]) == 340
random.seed(109)
for _ in range(200):
    a = [random.randint(0, 10) for _ in range(random.randint(1, 10))]
    n = len(a); best = 0
    for mask in range(1 << n):
        if mask & (mask >> 1): continue
        if n > 1 and (mask & 1) and (mask >> (n - 1) & 1): continue
        best = max(best, sum(a[i] for i in range(n) if mask >> i & 1))
    assert s.rob(a) == best, a
```
