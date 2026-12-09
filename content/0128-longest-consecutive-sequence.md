---
summary: 只從「序列起點」（x−1 不存在的 x）往上數；每個數最多被「數到」一次，雜湊集合讓總時間 O(n)。
tags: [hash set, sequence start, union find]
---

## 題目本質

給定未排序整數陣列 `nums`，回傳**值連續**的最長序列長度（元素在原陣列中的位置不限）。要求 O(n) 時間。

- `0 ≤ n ≤ 10⁵`，`-10⁹ ≤ nums[i] ≤ 10⁹`，可能有重複值
- `[100,4,200,1,3,2] → 4`（1,2,3,4）；`[0,3,7,2,5,8,4,6,0,1] → 9`

## 解法探索

### 排序很自然，但超時限

排序後線性掃描、遇到 `+1` 延長、遇到相同值跳過、否則重設，O(n log n)。這是正確且好寫的基準，但題目明確要求 O(n)。比較排序做不到 O(n)，所以要放棄「排序」，改問：**不排序的情況下，怎麼知道 x 的下一個數在不在？** → 雜湊集合，O(1) 查詢 `x+1`。

### 天真的集合法為何仍是 O(n²)

對每個 x 都往上數 `x+1, x+2, …`。對於 `[1,2,…,n]`，從 1 數 n 步、從 2 數 n−1 步……總共 O(n²)。問題在於：**從 2 開始數是浪費的**，因為它的結果一定被「從 1 開始數」涵蓋。

> [!key]
> 只有當 `x − 1` 不在集合中，x 才是某段連續序列的**起點**；只從起點往上數。

### 解法一：雜湊集合 + 只從起點擴展（核心解法）

#### 核心原理

每段極大連續序列恰有一個起點。從起點往上數會走過該段的每個元素一次；非起點直接跳過。因此所有「往上數」的步數加總 = 集合大小 ≤ n——這是**攤銷分析**：單次 while 可能很長，但總和有上界。

```python solution title="雜湊集合 O(n)"
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        s = set(nums)
        best = 0
        for x in s:                       # 遍歷集合而非 nums：避免重複值重複計算
            if x - 1 in s:                # 不是起點，跳過
                continue
            y = x
            while y + 1 in s:
                y += 1
            best = max(best, y - x + 1)
        return best
```

**實作陷阱**：若遍歷 `nums` 而不是 `s`，當輸入有大量重複的起點（如 `[1]*n + [2..n]`），同一起點被數 n 次，退化成 O(n²)。

#### 複雜度

時間 O(n)，空間 O(n)。

### 解法二：排序（過渡解法）

```python solution title="排序 O(n log n)"
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        if not nums:
            return 0
        nums = sorted(set(nums))
        best = cur = 1
        for i in range(1, len(nums)):
            cur = cur + 1 if nums[i] == nums[i - 1] + 1 else 1
            best = max(best, cur)
        return best
```

### 解法三：雜湊表記錄區間端點（補充解法）

另一種 O(n) 思路，適合**資料陸續到來**的情境：`length[x]` 記錄 x 所在區間的長度，但只保證**端點**上的值正確。加入新數 x 時，左鄰區間長度 `L = length[x−1]`、右鄰 `R = length[x+1]`，合併後長度 `L+R+1`，只需更新新區間的兩個端點 `x−L` 與 `x+R`。

```python solution title="區間端點合併（線上版）"
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        length = {}
        best = 0
        for x in nums:
            if x in length:
                continue
            L = length.get(x - 1, 0)
            R = length.get(x + 1, 0)
            total = L + R + 1
            length[x] = total             # 標記 x 已存在（值不一定再被用到）
            length[x - L] = total         # 更新左端點
            length[x + R] = total         # 更新右端點
            best = max(best, total)
        return best
```

這也可以視為一種特化的**併查集（Union-Find）**：每個數與 `x±1` 合併，答案是最大集合大小。通用併查集版本見 [[0323]]。

## 解法比較

| 解法 | 時間 | 空間 | 特點 |
|---|---|---|---|
| 排序 | O(n log n) | O(n) | 最直觀 |
| 集合 + 起點 | O(n) | O(n) | 攤銷分析，面試首選 |
| 端點合併 | O(n) | O(n) | 可線上處理資料流 |

## 知識遷移

**通用思維**
- **避免重複工作：只從「代表元」出發**。在一組會互相涵蓋的計算中，找出可以唯一識別的起點（這裡是 `x−1` 不存在）。
- **攤銷分析**：內層 while 看似讓複雜度變 O(n²)，但若能證明「每個元素總共只被處理常數次」，整體仍是線性。單調堆疊（[[0739]]）、滑動視窗（[[0003]]）的複雜度都靠同樣的論證。

**相關題目**
- [[0217]]：雜湊集合 O(1) 存在性查詢的基礎。
- [[0323]]、[[0684]]：併查集合併連通分量。
- [[0200]]：「連通分量的最大大小」——把數軸上的相鄰關係換成網格上的相鄰關係。

```python test
s = Solution()
assert s.longestConsecutive([100,4,200,1,3,2]) == 4
assert s.longestConsecutive([0,3,7,2,5,8,4,6,0,1]) == 9
assert s.longestConsecutive([]) == 0
assert s.longestConsecutive([1,0,1,2]) == 3
assert s.longestConsecutive([5]) == 1
assert s.longestConsecutive([9,1,4,7,3,-1,0,5,8,-1,6]) == 7
import random
random.seed(3)
for _ in range(200):
    a = [random.randint(-10, 10) for _ in range(random.randint(0, 15))]
    st = set(a); best = 0
    for x in st:
        y = x
        while y in st: y += 1
        best = max(best, y - x)
    assert s.longestConsecutive(a) == best, a
```
