---
summary: 目前最小的牌一定是某一組順子的開頭（沒有更小的牌能接在它前面）；所以反覆從最小的牌開始湊 groupSize 張連續的牌，缺牌就失敗。
tags: [greedy, counting, sorting, heap]
---

## 題目本質

手上有一些牌 `hand`，判斷能否把所有牌分成若干組，每組恰好 `groupSize` 張**連續**的牌。

- `1 ≤ len(hand) ≤ 10⁴`，`0 ≤ hand[i] ≤ 10⁹`，`1 ≤ groupSize ≤ len(hand)`
- `hand=[1,2,3,6,2,3,4,7,8], groupSize=3 → True`（[1,2,3]、[2,3,4]、[6,7,8]）；`hand=[1,2,3,4,5], groupSize=4 → False`

## 解法探索

### 從哪張牌開始

分組時最自然的困擾是：一張牌 x 可能屬於以 x、x−1、x−2…開頭的順子，選錯會導致之後失敗。

但**最小的牌**沒有這個問題：

> [!key]
> 目前最小的牌 m 不可能接在任何順子的中間或結尾（那需要更小的牌 m−1）。所以 m **必然是某一組的開頭**，這組一定是 `m, m+1, …, m+groupSize−1`。沒有選擇，也就不會選錯。

移除這一組之後，剩下的牌是同樣的問題，繼續找最小的牌。

前置檢查：`len(hand) % groupSize != 0` 時必然失敗。

### 解法一：計數 + 排序後的鍵（核心解法）

用 `Counter` 記錄每張牌的數量；依序看每個（從小到大的）不同牌值 x，若還有剩 `c = count[x]` 張，就必須以 x 為開頭組成 c 組順子——一次扣掉 `x..x+groupSize−1` 每張各 c 張。

```python solution title="計數 + 一次扣除整批"
class Solution:
    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        for x in sorted(count):
            c = count[x]
            if c == 0:
                continue
            for v in range(x, x + groupSize):      # 以 x 開頭的 c 組順子
                if count[v] < c:
                    return False
                count[v] -= c
        return True
```

**一次扣除 c 組**：當最小的牌有 c 張，它們都必須是順子的開頭，所以可以一次處理，不必一組一組做。

時間 O(n log n + n·groupSize)，最壞（每個值只有一張）O(n log n + n·g)；實際上每個值只會作為開頭被處理一次，而每次扣除 g 個值。空間 O(n)。

### 解法二：最小堆積（補充解法）

用最小堆積存放不同牌值，堆頂即目前最小的牌。逐組湊順子，某牌數量歸零時必須恰好是堆頂（否則中間出現斷層，之後一定失敗）。

```python solution title="最小堆積"
class Solution:
    def isNStraightHand(self, hand: List[int], groupSize: int) -> bool:
        if len(hand) % groupSize:
            return False
        count = Counter(hand)
        heap = list(count)
        heapq.heapify(heap)
        while heap:
            first = heap[0]
            for v in range(first, first + groupSize):
                if count[v] == 0:
                    return False
                count[v] -= 1
                if count[v] == 0:
                    if v != heap[0]:              # 用完的不是最小值：會留下無法成組的較小牌
                        return False
                    heapq.heappop(heap)
        return True
```

**為什麼「歸零者必須是堆頂」**：若 v 歸零但堆頂 h < v 還有剩，h 之後需要 v 來組成順子（h 必須是開頭，順子會經過 v），但 v 已經用完——必然失敗。

## 知識遷移

- **貪婪的關鍵：找出「沒有選擇」的元素**。最小的牌、最早結束的區間（[[0435]]）、最左邊的端點——這些極端元素的處理方式往往是確定的。
- 劃分為 k 個連續數字的集合（LeetCode 1296）是同一題。
- 分割陣列為連續子序列（LeetCode 659，長度 ≥ 3 即可）：需要額外記錄「以 x 結尾的順子有幾條」以決定 x+1 要接上去還是開新的。
- **相關題目**：[[0128]]（連續序列）、[[0621]]（頻率計數 + 貪婪）、[[0763]]。

```python test
s = Solution()
assert s.isNStraightHand([1,2,3,6,2,3,4,7,8], 3) is True
assert s.isNStraightHand([1,2,3,4,5], 4) is False
assert s.isNStraightHand([1], 1) is True
assert s.isNStraightHand([1,1,2,2,3,3], 3) is True
assert s.isNStraightHand([1,2,4,5,6,7], 3) is False
assert s.isNStraightHand([8,10,12], 3) is False
random.seed(227)
def brute(h, g):
    h = sorted(h)
    while h:
        m = h[0]
        for v in range(m, m + g):
            if v not in h: return False
            h.remove(v)
    return True
for _ in range(300):
    g = random.randint(1, 4)
    h = [random.randint(0, 6) for _ in range(g * random.randint(1, 4))]
    assert s.isNStraightHand(h[:], g) == brute(h, g), (h, g)
```
