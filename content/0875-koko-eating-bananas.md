---
summary: 不是在陣列上二分，而是在「答案（速度 k）」上二分：速度越快越可能來得及，這個單調性讓我們找最小的可行 k。
tags: [binary search on answer, monotonic predicate]
---

## 題目本質

有 `n` 堆香蕉 `piles[i]`，守衛 `h` 小時後回來。Koko 每小時選一堆吃最多 `k` 根（不足 k 就吃完那堆，**該小時剩餘時間浪費**）。求能在 `h` 小時內吃完的**最小整數速度 k**。

- `1 ≤ n ≤ 10⁴`，`n ≤ h ≤ 10⁹`，`1 ≤ piles[i] ≤ 10⁹`
- `piles=[3,6,7,11], h=8 → 4`；`piles=[30,11,23,4,20], h=5 → 30`

## 解法探索

### 給定 k，能不能吃完？

先解決「判定」問題：速度為 k 時，第 i 堆需要 `⌈piles[i] / k⌉` 小時（不能同時吃兩堆）。總時數

> `hours(k) = Σ ⌈piles[i] / k⌉`

能吃完 ⇔ `hours(k) ≤ h`。判定只要 O(n)。

### 從判定到最佳化：單調性

`k` 越大，每堆所需時數不增，`hours(k)` **單調不增**。所以 `ok(k) = hours(k) ≤ h` 呈現：

```diagram title="ok(k) 的形狀"
k:     1  2  3  4  5  6 ...
ok:    F  F  F  T  T  T ...      ← 找第一個 T
```

> [!key]
> 「找最小的 k 使 ok(k) 為真」＝在**答案空間**上二分（binary search on answer），套用 [[0704]] 的「第一個 True」模板。

答案範圍：
- 下界 1（速度至少 1）；
- 上界 `max(piles)`：此速度下每堆恰 1 小時，共 n ≤ h 小時，一定可行。更大的 k 沒有意義。

### 解法一：二分答案（核心解法）

```python solution title="二分答案 O(n log M)"
class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        def ok(k: int) -> bool:
            return sum((p + k - 1) // k for p in piles) <= h   # 整數上取整

        l, r = 1, max(piles)          # 答案在 [l, r]，且 ok(r) 必為真
        while l < r:
            m = (l + r) // 2
            if ok(m):
                r = m                 # m 可行，答案 <= m
            else:
                l = m + 1             # m 不可行，答案 > m
        return l
```

**實作細節**
- 上取整用 `(p + k − 1) // k` 或 `-(-p // k)`，避免 `math.ceil(p / k)` 的浮點誤差（p 可到 10⁹，雖在雙精度範圍內，但整數寫法更穩）。
- 也可加入提早結束：累加超過 h 就直接回傳 False。

#### 複雜度

設 M = max(piles)。二分 O(log M) 次 × 每次判定 O(n) → **O(n log M)**，約 10⁴ × 30 = 3×10⁵。空間 O(1)。

### 過渡解法：從 1 開始線性嘗試

`k = 1, 2, 3, …` 第一個可行者即答案。正確但最壞 O(n·M)，M 可達 10⁹。它的價值是讓人看清「答案具有單調性」——線性嘗試能成功，正是因為第一個可行的 k 之後全部可行。

## 解法比較

| 解法 | 時間 | 思維 |
|---|---|---|
| 線性嘗試 | O(n·M) | 枚舉答案 |
| 二分答案 | O(n log M) | 單調判定 + 二分 |

## 知識遷移

**二分答案的適用條件**
1. 答案在一個有序範圍內（通常是整數或實數區間）。
2. 存在判定函式 `ok(x)`，且它對 x **單調**（某點之後全真或全假）。
3. 判定比直接求解容易。

**辨識線索**：「最小的最大值」「最大的最小值」「最少需要多少速度/容量/天數才能……」。

**同型題**
- 在 D 天內運送包裹的最小載重（LeetCode 1011）：`ok(cap)` = 以容量 cap 貪婪裝載所需天數 ≤ D。
- 分割陣列的最大值最小化（LeetCode 410）：同上。
- 製作 m 束花的最少天數（LeetCode 1482）。
- [[0778]]：在「水位 t」上二分，判定 = 水位 t 時能否從起點走到終點（也可用 Dijkstra）。

**失效條件**：判定不單調時（例如答案越大不一定越好），不能二分。

```python test
s = Solution()
assert s.minEatingSpeed([3,6,7,11], 8) == 4
assert s.minEatingSpeed([30,11,23,4,20], 5) == 30
assert s.minEatingSpeed([30,11,23,4,20], 6) == 23
assert s.minEatingSpeed([1], 1) == 1
assert s.minEatingSpeed([1000000000], 2) == 500000000
assert s.minEatingSpeed([312884470], 968709470) == 1
import random
random.seed(13)
for _ in range(200):
    p = [random.randint(1, 20) for _ in range(random.randint(1, 6))]
    h = random.randint(len(p), 40)
    k = 1
    while sum(-(-x // k) for x in p) > h: k += 1
    assert s.minEatingSpeed(p, h) == k
```
