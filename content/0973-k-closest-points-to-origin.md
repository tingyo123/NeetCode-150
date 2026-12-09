---
summary: 比較距離時用平方即可（避免開根號）；最近的 k 個＝「前 k 小」：大小為 k 的最大堆積淘汰最遠者，或快速選擇平均 O(n) 分割出前 k 個。
tags: [heap, quickselect, top k, geometry]
---

## 題目本質

給定平面上的點 `points[i] = [x, y]`，回傳距離原點最近的 `k` 個點（順序不限，答案保證唯一）。

- `1 ≤ k ≤ n ≤ 10⁴`，座標範圍 ±10⁴
- `[[1,3],[-2,2]], k=1 → [[-2,2]]`；`[[3,3],[5,-1],[-2,4]], k=2 → [[3,3],[-2,4]]`

## 解法探索

### 距離比較不需要開根號

`√a < √b ⇔ a < b`（a, b ≥ 0），所以直接比較 `x² + y²`。避免浮點運算，結果精確。

### 這是「前 k 小」問題

與 [[0347]] 相同的工具箱：

- 全排序：O(n log n)。
- 大小為 k 的**最大**堆積：保存目前最近的 k 個，堆頂是其中最遠的；新點若更近就替換堆頂。O(n log k)。
- 快速選擇：平均 O(n)，只把陣列分割成「前 k 個」與「其餘」，不需要完全排序。

### 解法一：排序（過渡解法）

```python solution title="排序 O(n log n)"
class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        return sorted(points, key=lambda p: p[0] * p[0] + p[1] * p[1])[:k]
```

### 解法二：大小為 k 的最大堆積（核心解法）

```python solution title="最大堆積 O(n log k)"
class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        heap = []                                   # (-距離², x, y)：負值模擬最大堆積
        for x, y in points:
            d = -(x * x + y * y)
            if len(heap) < k:
                heapq.heappush(heap, (d, x, y))
            elif d > heap[0][0]:                    # 比目前最遠者更近
                heapq.heapreplace(heap, (d, x, y))
        return [[x, y] for _, x, y in heap]
```

適合**資料流**或 k ≪ n 的情境；空間只需 O(k)。

### 解法三：快速選擇（核心解法：平均線性）

#### 思路推導

我們只要「最近的 k 個」這個**集合**，不需要它們彼此有序。快速排序的分割（partition）一次就能把陣列分成「≤ 樞紐」與「> 樞紐」兩部分；若左半恰好有 k 個，就完成了。否則只需在**包含第 k 個位置的那一側**繼續分割——不像快速排序要處理兩側。

期望成本 n + n/2 + n/4 + … = O(n)。隨機選樞紐避免刻意構造的最壞情況 O(n²)。

```python solution title="快速選擇 平均 O(n)"
class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        dist = lambda p: p[0] * p[0] + p[1] * p[1]

        def partition(lo, hi):                      # Lomuto：回傳樞紐最終位置
            r = random.randint(lo, hi)
            points[r], points[hi] = points[hi], points[r]
            pivot = dist(points[hi])
            i = lo
            for j in range(lo, hi):
                if dist(points[j]) < pivot:
                    points[i], points[j] = points[j], points[i]
                    i += 1
            points[i], points[hi] = points[hi], points[i]
            return i

        lo, hi = 0, len(points) - 1
        while lo < hi:
            p = partition(lo, hi)
            if p == k:                              # 左側恰好 k 個（索引 0..k-1）
                break
            if p < k:
                lo = p + 1
            else:
                hi = p - 1
        return points[:k]
```

**迴圈的不變量**：前 k 小的點中，`[0, lo)` 的部分已就位，`(hi, n)` 的元素都不在前 k 小之中；第 k 個位置（分界）落在 `[lo, hi]` 內。

## 解法比較

| 解法 | 時間 | 空間 | 適用 |
|---|---|---|---|
| 排序 | O(n log n) | O(n) | 簡單；需要有序輸出 |
| 最大堆積 | O(n log k) | O(k) | 資料流、k 小 |
| 快速選擇 | 平均 O(n)，最壞 O(n²) | O(1) | 一次性、全部資料在記憶體中 |

## 知識遷移

- **比較時省略單調變換**：開根號、取對數等單調函式不改變大小順序，可以省略。
- **快速選擇的通用性**：[[0215]] 是最純粹的版本；中位數、百分位數的線性時間演算法（median of medians 保證最壞 O(n)）。
- **前 k 個 / 第 k 個家族**：[[0347]]、[[0703]]、[[0215]]、[[0023]]。

```python test
s = Solution()
norm = lambda r: sorted(map(tuple, r))
assert norm(s.kClosest([[1,3],[-2,2]], 1)) == [(-2,2)]
assert norm(s.kClosest([[3,3],[5,-1],[-2,4]], 2)) == [(-2,4),(3,3)]
assert norm(s.kClosest([[0,1],[1,0]], 2)) == [(0,1),(1,0)]
random.seed(67)
for _ in range(200):
    pts = list({(random.randint(-9, 9), random.randint(-9, 9)) for _ in range(random.randint(1, 15))})
    pts.sort(key=lambda p: p[0]**2 + p[1]**2)
    k = random.randint(1, len(pts))
    if k < len(pts) and pts[k-1][0]**2 + pts[k-1][1]**2 == pts[k][0]**2 + pts[k][1]**2:
        continue                                    # 答案不唯一的情況略過
    shuffled = [list(p) for p in pts]; random.shuffle(shuffled)
    assert norm(s.kClosest(shuffled, k)) == sorted(pts[:k])
```
