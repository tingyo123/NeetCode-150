---
summary: 分成兩個等和子集 ⇔ 存在子集和為 total/2；這是 0/1 背包的可行性問題，可達和的集合逐個元素擴充，倒序更新一維陣列以確保每個元素只用一次；Python 可用位元集一行完成。
tags: [dynamic programming, 0/1 knapsack, subset sum, bitset]
---

## 題目本質

判斷正整數陣列能否分成兩個**元素和相等**的子集。

- `1 ≤ n ≤ 200`，`1 ≤ nums[i] ≤ 100`
- `[1,5,11,5] → True`（[1,5,5] 與 [11]）；`[1,2,3,5] → False`

## 解法探索

### 化簡

兩個子集和相等 ⇔ 每一半都是 `total / 2`：
- `total` 為奇數 → 不可能；
- 否則問題化為**子集和（subset sum）**：能否選出一些元素，和恰為 `target = total / 2`？選中的那些就是一半，剩下的自然是另一半。

### 為何不用回溯

每個元素選或不選，2²⁰⁰ 種組合，不可能窮舉。但「和」的範圍很小：最多 200 × 100 = 2×10⁴，target ≤ 10⁴。**以「可達的和」作為狀態**，狀態數只有 10⁴。

> [!key]
> `can[s]` = 只用目前處理過的元素，能否湊出和 s。處理新元素 x 時：`can[s] = can[s] or can[s − x]`（不選 x / 選 x）。

這是 **0/1 背包**的可行性版本：每個物品只能用一次。

### 解法一：一維 DP，倒序更新（核心解法）

#### 為什麼要倒序

用一維陣列時，`can[s]` 依賴「處理 x **之前**」的 `can[s − x]`。若 s 由小到大更新，`can[s − x]` 可能已經在這一輪被更新過（代表已經用了 x），再用它更新 `can[s]` 就等於**把 x 用了兩次**——那是完全背包（[[0322]]）。由大到小更新可以避免這個問題。

```python solution title="0/1 背包 O(n · target)"
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        can = [True] + [False] * target
        for x in nums:
            for s in range(target, x - 1, -1):      # 倒序：每個元素只用一次
                if can[s - x]:
                    can[s] = True
            if can[target]:
                return True                         # 提早結束
        return can[target]
```

時間 O(n · target) = 200 × 10⁴ = 2×10⁶，空間 O(target)。

### 解法二：可達和集合（補充解法）

直接維護「目前可達的和」集合：每個元素 x 讓集合變成 `S ∪ {s + x : s ∈ S}`。語意最清楚，等價於解法一。

```python solution title="可達和集合"
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        reach = {0}
        for x in nums:
            reach |= {s + x for s in reach if s + x <= target}
            if target in reach:
                return True
        return False
```

### 解法三：位元集（補充解法：常數最小）

把可達和集合編碼成一個大整數的位元：第 s 位為 1 代表可達。加入 x 就是 `bits |= bits << x`——一次位元運算完成整個「選 x」的轉移。Python 大整數的位元運算是 C 實作，非常快。

```python solution title="位元集"
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        bits = 1                                    # 只有和 0 可達
        for x in nums:
            bits |= bits << x
        return bool(bits >> (total // 2) & 1)
```

時間 O(n · total / w)，w 為機器字長。

## 解法比較

| 解法 | 時間 | 特點 |
|---|---|---|
| 回溯 | O(2ⁿ) | 不可行 |
| 一維 DP 倒序 | O(n · target) | 標準背包寫法 |
| 集合 | O(n · target) | 語意最清楚 |
| 位元集 | O(n · total / w) | 最快、最短 |

## 知識遷移

**0/1 背包 vs. 完全背包的關鍵差異**：一維陣列的更新方向。
- 0/1（每個物品一次）：容量**倒序**——本題、[[0494]]。
- 完全（無限次）：容量**正序**——[[0322]]、[[0518]]。

**子集和的變形**
- [[0494]]：目標和 → 化為子集和計數。
- 最後一塊石頭的重量 II（LeetCode 1049）：把石頭分成兩堆使差最小 → 找最接近 total/2 的可達和。
- 分割成 k 個等和子集（LeetCode 698）：狀態壓縮 DP 或回溯 + 剪枝，因為 k > 2 時無法化為單一子集和。

```python test
s = Solution()
assert s.canPartition([1,5,11,5]) is True
assert s.canPartition([1,2,3,5]) is False
assert s.canPartition([1]) is False
assert s.canPartition([2,2]) is True
assert s.canPartition([100] * 200) is True
assert s.canPartition([1,2,5]) is False
random.seed(149)
for _ in range(200):
    a = [random.randint(1, 10) for _ in range(random.randint(1, 10))]
    exp = any(2 * sum(a[i] for i in range(len(a)) if m >> i & 1) == sum(a) for m in range(1 << len(a)))
    assert s.canPartition(a) == exp
```
