---
summary: O(n²) DP：dp[i] = 以 nums[i] 結尾的 LIS 長度。O(n log n)：tails[k] 記錄長度 k+1 的遞增子序列「最小可能的結尾」，它是遞增的，新元素用二分找到要替換的位置。
tags: [dynamic programming, binary search, patience sorting, LIS]
---

## 題目本質

求最長**嚴格遞增子序列**（LIS，不要求連續）的長度。

- `1 ≤ n ≤ 2500`，`-10⁴ ≤ nums[i] ≤ 10⁴`
- `[10,9,2,5,3,7,101,18] → 4`（例如 2,3,7,18）；`[0,1,0,3,2,3] → 4`；`[7,7,7,7] → 1`
- 進階：O(n log n)。

## 解法探索

### 狀態該怎麼定義

「前 i 個元素的 LIS 長度」不夠——要知道能不能接上 `nums[i]`，需要知道子序列的**最後一個元素**。所以定義：

> [!key]
> `dp[i]` = **以 `nums[i]` 結尾**的最長遞增子序列長度。
> `dp[i] = 1 + max(dp[j] for j < i if nums[j] < nums[i])`（沒有可接的 j 則為 1）。答案是 `max(dp)`。

「以 i 結尾」是子序列 / 子陣列 DP 的常見狀態定義：它固定了「最後一個元素」，讓轉移條件可以被檢查。

### 解法一：O(n²) DP（核心解法）

```python solution title="DP O(n²)"
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        n = len(nums)
        dp = [1] * n
        for i in range(n):
            for j in range(i):
                if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                    dp[i] = dp[j] + 1
        return max(dp)
```

n = 2500 時約 3×10⁶ 次比較，可行。空間 O(n)。

### 解法二：貪婪 + 二分（核心解法：O(n log n)）

#### 換一個狀態

問：「長度為 k 的遞增子序列，結尾最小可以是多少？」記為 `tails[k−1]`。

直覺：結尾越小，越容易被後面的元素接上。所以對每個長度只需記住**最小的結尾**。

**`tails` 是嚴格遞增的**：若長度 k+1 的子序列結尾為 t，去掉最後一個元素得到長度 k 的子序列，其結尾 < t，所以 `tails[k−1] < tails[k]`。

處理新元素 x：
- 若 x 大於所有 tails：可以接在最長的子序列後面，`tails.append(x)`，LIS 長度 +1。
- 否則：找到第一個 `tails[k] ≥ x`，用 x 取代它——長度 k+1 的子序列現在可以用更小的 x 結尾（接在長度 k 的子序列後面，因為 `tails[k−1] < x`）。

因為 tails 有序，「找第一個 ≥ x」用二分（lower bound，[[0704]]）。

```python solution title="tails + 二分 O(n log n)"
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        tails = []
        for x in nums:
            k = bisect_left(tails, x)          # 第一個 >= x 的位置（嚴格遞增用 bisect_left）
            if k == len(tails):
                tails.append(x)
            else:
                tails[k] = x                   # 同長度下更小的結尾
        return len(tails)
```

> [!warn]
> `tails` **不是**一個真正的 LIS，只是各長度的最小結尾。例如 `[3,4,1]` 結束時 `tails = [1,4]`，但 `[1,4]` 不是原陣列的子序列。它的**長度**才是答案。

**嚴格 vs. 非嚴格**：嚴格遞增用 `bisect_left`（等於 x 的會被替換，不會延長）；若改求「非遞減」子序列，改用 `bisect_right`。

時間 O(n log n)，空間 O(n)。這個方法也叫「耐心排序（patience sorting）」：`tails` 是每一疊牌的頂牌。

### 補充：線段樹 / BIT

把值離散化後，`dp[i] = 1 + max(dp[j] : nums[j] < nums[i])` 是「值域前綴最大值查詢」，用樹狀陣列可做到 O(n log n)，並且容易推廣到「LIS 的數量」（LeetCode 673）等變形。

```python solution title="樹狀陣列（BIT）O(n log n)"
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        ranks = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}   # 離散化：值 → 1..m
        m = len(ranks)
        tree = [0] * (m + 1)                  # 樹狀陣列：值域前綴的最大 dp
        best = 0
        for x in nums:
            r = ranks[x]
            i, cur = r - 1, 0
            while i > 0:                      # 查詢：所有值 < x 的 dp 最大值
                cur = max(cur, tree[i])
                i -= i & -i
            cur += 1                          # dp[x] = 1 + max(dp[j] : nums[j] < x)
            best = max(best, cur)
            i = r
            while i <= m:                     # 更新：涵蓋 rank r 的節點
                tree[i] = max(tree[i], cur)
                i += i & -i
        return best
```

## 解法比較

| 解法 | 時間 | 可還原序列 | 推廣性 |
|---|---|---|---|
| O(n²) DP | O(n²) | 是（記錄前驅） | 高：條件可任意改 |
| tails + 二分 | O(n log n) | 需額外記錄 | 僅限「遞增」這類可二分的條件 |
| BIT / 線段樹 | O(n log n) | 是 | 高 |

## 知識遷移

- **「以 i 結尾」的狀態**：[[0053]]、[[0152]]、本題。
- **LIS 的變形**：
  - 俄羅斯套娃信封（LeetCode 354）：按寬度遞增、同寬度高度**遞減**排序，再對高度求 LIS。
  - 最大整除子集（LeetCode 368）：條件改為整除，用 O(n²) DP。
  - 最少刪除使陣列遞增、最長數對鏈（LeetCode 646）。
- **貪婪 + 二分維護最優結尾**：這個「對每個長度保留最佳代表」的技巧，也出現在 [[0435]] 等區間題中。
- [[1143]]：兩個序列的最長公共子序列，二維 DP。

```python test
s = Solution()
assert s.lengthOfLIS([10,9,2,5,3,7,101,18]) == 4
assert s.lengthOfLIS([0,1,0,3,2,3]) == 4
assert s.lengthOfLIS([7,7,7,7]) == 1
assert s.lengthOfLIS([1]) == 1
assert s.lengthOfLIS([4,10,4,3,8,9]) == 3
random.seed(139)
for _ in range(200):
    a = [random.randint(-5, 5) for _ in range(random.randint(1, 12))]
    best = 0
    for mask in range(1, 1 << len(a)):
        seq = [a[i] for i in range(len(a)) if mask >> i & 1]
        if all(x < y for x, y in zip(seq, seq[1:])): best = max(best, len(seq))
    assert s.lengthOfLIS(a) == best
```
