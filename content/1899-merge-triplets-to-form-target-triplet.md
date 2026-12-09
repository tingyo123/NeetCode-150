---
summary: 合併是逐位取 max，只會變大不會變小；任何有一位超過 target 的三元組都不能用。其餘「安全」的三元組全部合併也無妨，只需檢查它們能否在三個位置上各自湊到 target 的值。
tags: [greedy, max operation, filtering]
---

## 題目本質

有一組三元組 `triplets[i] = [a, b, c]` 與目標 `target = [x, y, z]`。可以任意次選兩個三元組 i、j，把 j 更新為**逐位最大值** `[max(aᵢ,aⱼ), max(bᵢ,bⱼ), max(cᵢ,cⱼ)]`。判斷能否讓某個三元組變成 target。

- `1 ≤ len(triplets) ≤ 10⁵`，值域 `1..1000`
- `[[2,5,3],[1,8,4],[1,7,5]], target=[2,7,5] → True`（合併第 1 與第 3 個）
- `[[3,4,5],[4,5,6]], target=[3,2,5] → False`

## 解法探索

### max 運算的單調性

逐位取 max 有兩個性質：

1. **只會變大**：一旦某一位超過 target，之後無論如何合併都回不去。
2. **與順序、次數無關**：最終結果就是所有參與合併的三元組的逐位最大值。

所以問題變成：**能否選出一些三元組，使其逐位最大值恰好等於 target？**

### 過濾 + 覆蓋

> [!key]
> - 任何有一位 > target 對應位的三元組都不能選（會讓結果超過）。
> - 剩下的「安全」三元組，**全部都選也不會超過 target**——選越多只會讓最大值越接近 target。
> - 因此只需檢查：在所有安全三元組中，第 k 位的最大值是否恰好等於 target 的第 k 位（k = 0, 1, 2）。等價地，每一位都有某個安全三元組在該位上**等於** target。

不需要搜尋任何組合——全選安全的三元組就是最佳選擇。

### 解法一：過濾 + 檢查三個位置（核心解法）

```python solution title="一次掃描 O(n)"
class Solution:
    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
        found = set()                               # 已有安全三元組在這些位置等於 target
        for t in triplets:
            if t[0] > target[0] or t[1] > target[1] or t[2] > target[2]:
                continue                            # 不安全：會超過 target
            for k in range(3):
                if t[k] == target[k]:
                    found.add(k)
        return len(found) == 3
```

時間 O(n)，空間 O(1)。

### 補充寫法：直接計算安全三元組的逐位最大值

```python solution title="逐位最大值"
class Solution:
    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
        best = [0, 0, 0]
        for a, b, c in triplets:
            if a <= target[0] and b <= target[1] and c <= target[2]:
                best = [max(best[0], a), max(best[1], b), max(best[2], c)]
        return best == target
```

這直接實作了「全選安全三元組」的論證。

## 知識遷移

- **單調運算下的貪婪**：當操作只會讓狀態單調變化（max、OR、集合聯集），「會越界的元素一律排除、其餘全用」常常就是最佳策略。
  - 位元 OR 版本：選出一些數使 OR 恰好等於 target → 排除有 target 中沒有的位元的數，其餘全部 OR 起來比較。
- **與搜尋的對比**：如果運算是加法（[[0416]]、[[0494]]），就沒有這種單調性質，需要 DP。
- **相關題目**：[[0846]]、[[0055]]（同樣是「找出狀態的單調結構」後的貪婪）。

```python test
s = Solution()
assert s.mergeTriplets([[2,5,3],[1,8,4],[1,7,5]], [2,7,5]) is True
assert s.mergeTriplets([[3,4,5],[4,5,6]], [3,2,5]) is False
assert s.mergeTriplets([[2,5,3],[2,3,4],[1,2,5],[5,2,3]], [5,5,5]) is True
assert s.mergeTriplets([[1,1,1]], [1,1,1]) is True
assert s.mergeTriplets([[1,2,3],[1,2,3]], [1,2,4]) is False
```
