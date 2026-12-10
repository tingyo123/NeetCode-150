---
summary: answer[i] = (i 左邊所有數的乘積) × (i 右邊所有數的乘積)；前綴積與後綴積各掃一次，不需除法，也自然處理 0。
tags: [prefix product, suffix product]
---

## 題目本質

回傳陣列 `answer`，其中 `answer[i]` 為 `nums` 中**除了 `nums[i]` 以外**所有元素的乘積。

- `2 ≤ n ≤ 10⁵`，`-30 ≤ nums[i] ≤ 30`，任何前後綴乘積都在 32 位元整數範圍內
- **不可使用除法**，時間 O(n)
- 進階：O(1) 額外空間（輸出陣列不計）
- `[1,2,3,4] → [24,12,8,6]`；`[-1,1,0,-3,3] → [0,0,9,0,0]`

## 解法探索

### 為什麼禁止除法

最直覺的做法是「總乘積 ÷ nums[i]」。但 `nums[i] = 0` 時無法除；要正確處理必須分情況（零的個數為 0、1、≥2）。題目禁止除法，迫使我們找一個**結構性**的方法。

### 把「除了自己」拆成兩段

「除了 `i` 以外的所有元素」正好是兩段連續區間：`[0, i-1]` 與 `[i+1, n-1]`。

> [!key]
> `answer[i] = prefix[i] × suffix[i]`，其中 `prefix[i] = nums[0]·…·nums[i-1]`、`suffix[i] = nums[i+1]·…·nums[n-1]`（空區間乘積為 1）。

而前綴積可遞推：`prefix[i] = prefix[i-1] × nums[i-1]`，後綴積同理從右往左。這與 [[0042]] 的前後綴最大值是同一個技巧——**把「排除自己的全域彙總」拆成左右兩個可遞推的部分**。

### 解法一：前綴積 + 後綴積陣列（核心解法）

```python solution title="兩個輔助陣列 O(n) / O(n)"
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        prefix, suffix = [1] * n, [1] * n
        for i in range(1, n):
            prefix[i] = prefix[i - 1] * nums[i - 1]
        for i in range(n - 2, -1, -1):
            suffix[i] = suffix[i + 1] * nums[i + 1]
        return [prefix[i] * suffix[i] for i in range(n)]
```

### 解法二：輸出陣列兼作前綴，後綴用單一變數（核心解法：O(1) 空間）

#### 思路推導

第二次掃描（從右往左）時，`suffix[i]` 只依賴 `suffix[i+1]`——只需一個變數滾動。而 `prefix` 可以直接寫在輸出陣列中，第二輪再原地乘上後綴。

```python solution title="O(1) 額外空間"
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [1] * n
        for i in range(1, n):                # ans[i] = nums[0..i-1] 的乘積
            ans[i] = ans[i - 1] * nums[i - 1]
        right = 1                            # nums[i+1..n-1] 的乘積
        for i in range(n - 1, -1, -1):
            ans[i] *= right
            right *= nums[i]                 # 用完再納入 nums[i]，保證「不含自己」
        return ans
```

**實作陷阱**：第二輪中 `right *= nums[i]` 必須在 `ans[i] *= right` **之後**，否則把自己乘進去。

#### 複雜度

時間 O(n)，額外空間 O(1)（不計輸出）。

### 補充：除法版的零處理（過渡思路）

若允許除法：零的個數 = 0 → `total // x`；= 1 → 只有零的位置得到「非零元素乘積」，其餘為 0；≥ 2 → 全為 0。這個分情況討論本身是好練習，但前後綴法不需要任何特判，更穩健。

```python solution title="除法 + 零的分情況"
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        zeros = nums.count(0)
        prod = 1
        for x in nums:
            if x != 0:
                prod *= x                     # 非零元素的乘積
        if zeros >= 2:
            return [0] * len(nums)            # 任何位置的「其餘元素」都含 0
        if zeros == 1:
            return [prod if x == 0 else 0 for x in nums]   # 只有 0 的位置能避開那個 0
        return [prod // x for x in nums]
```

## 解法比較

| 解法 | 時間 | 額外空間 | 備註 |
|---|---|---|---|
| 暴力（每格重算） | O(n²) | O(1) | 瓶頸：前後綴被重複計算 |
| 前後綴陣列 | O(n) | O(n) | 最易說明正確性 |
| 輸出陣列 + 滾動變數 | O(n) | O(1) | 面試要求的最終形 |
| 除法 + 零計數 | O(n) | O(1) | 本題禁止；需處理零 |

## 知識遷移

**通用思維：排除自身的彙總 = 左側彙總 ⊕ 右側彙總**，只要運算 ⊕ 滿足結合律（加、乘、max、min、gcd、xor 皆可）。

- [[0042]]：前後綴最大值。
- 前綴和：區間和 `sum(l..r) = P[r+1] − P[l]`；這需要運算**可逆**（加法有減法）。乘法遇到 0 不可逆，所以本題改用「兩側分別計算」而非「整體減去自己」。這正是禁止除法的深層原因。
- [[0152]]：同樣處理乘積與 0、負號，但是求最大子陣列乘積。
- 進階變形：「除自己以外的最大值」可直接用前後綴 max；「區間查詢 + 更新」則需要線段樹。

```python test
s = Solution()
assert s.productExceptSelf([1,2,3,4]) == [24,12,8,6]
assert s.productExceptSelf([-1,1,0,-3,3]) == [0,0,9,0,0]
assert s.productExceptSelf([0,0]) == [0,0]
assert s.productExceptSelf([2,3]) == [3,2]
assert s.productExceptSelf([0,4,5]) == [20,0,0]
import random
random.seed(7)
for _ in range(200):
    a = [random.randint(-3, 3) for _ in range(random.randint(2, 8))]
    exp = []
    for i in range(len(a)):
        p = 1
        for j, v in enumerate(a):
            if j != i: p *= v
        exp.append(p)
    assert s.productExceptSelf(a) == exp
```
