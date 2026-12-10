---
summary: 最大矩形的高度必等於某根柱子的高度；以柱 i 為高的最寬矩形，延伸到左右第一根更矮的柱子為止——單調遞增堆疊一次找出所有柱子的左右邊界。
tags: [monotonic stack, previous smaller, next smaller]
---

## 題目本質

`heights[i]` 為寬 1 的柱子高度，求直方圖中能圍出的最大矩形面積。

- `1 ≤ n ≤ 10⁵`，`0 ≤ heights[i] ≤ 10⁴`
- `[2,1,5,6,2,3] → 10`（高 5、寬 2：柱 2 與柱 3）；`[2,4] → 4`

## 解法探索

### 縮小候選：枚舉「高度」而非「區間」

枚舉所有區間 `[l, r]`、高度取區間最小值，O(n²)（邊擴邊維護最小值）。仍太慢。

觀察：最大矩形一定被某根柱子「頂住」——如果矩形的高度比區間內所有柱子都矮，就可以再加高。所以

> [!key]
> 最大矩形的高度必定等於某根柱子 i 的高度，且以 `heights[i]` 為高時，矩形應盡量向左右延伸，直到遇見**比它矮**的柱子。
> 面積 = `heights[i] × (right[i] − left[i] − 1)`，其中 `left[i]`／`right[i]` 是左／右側第一根更矮柱子的索引。

問題化為：對每根柱子求「上一個更小元素」與「下一個更小元素」——[[0739]] 的單調堆疊模板（方向改為「更小」）。

### 解法一：兩次單調堆疊（核心解法：概念最清晰）

```python solution title="分別求左右邊界"
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        n = len(heights)
        left, right = [-1] * n, [n] * n
        stack = []
        for i, h in enumerate(heights):           # 上一個更矮的柱子
            while stack and heights[stack[-1]] >= h:
                stack.pop()
            left[i] = stack[-1] if stack else -1
            stack.append(i)
        stack = []
        for i in range(n - 1, -1, -1):            # 下一個更矮的柱子
            while stack and heights[stack[-1]] >= heights[i]:
                stack.pop()
            right[i] = stack[-1] if stack else n
            stack.append(i)
        return max(heights[i] * (right[i] - left[i] - 1) for i in range(n))
```

**相等高度的處理**：兩次都以 `>=` 彈出，所以留在堆頂的是**嚴格更矮**的柱子，`left[i]`、`right[i]` 都是「第一根 `< heights[i]` 的柱子」。一群等高柱子因此都會延伸到整群兩端，得到相同且正確的面積。

### 解法二：一次掃描，在彈出時結算（核心解法）

#### 思路推導

維護索引的**遞增**堆疊。當新柱子 `h` 比堆頂矮時，堆頂柱子 `top` 的**右邊界就確定了**（就是目前位置 i）；而它的**左邊界**是堆疊中它下面的那個元素（遞增堆疊中，下面的元素就是它左側第一根更矮的柱子）。於是彈出時即可結算它的面積。

在最後加一根高度 0 的哨兵柱，迫使所有剩餘柱子被彈出結算。

```python solution title="單調堆疊一次掃描 O(n)"
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        stack = []                                # 索引，對應高度遞增
        best = 0
        for i, h in enumerate(heights + [0]):     # 哨兵 0：最後清空堆疊
            while stack and heights[stack[-1]] >= h:
                top = stack.pop()
                height = heights[top]
                left = stack[-1] if stack else -1 # 左側第一根更矮的柱子
                best = max(best, height * (i - left - 1))
            stack.append(i)
        return best
```

`heights + [0]` 建立新串列，`heights[stack[-1]]` 存取時哨兵的索引 n 不會被讀取到（它只在最後被推入，迴圈已結束）。

#### 複雜度

每個索引進出堆疊各一次 → O(n)；空間 O(n)。

### 補充：分治

以區間最小值所在位置切分：最大矩形要嘛跨越最小值（高 = 最小值，寬 = 整個區間），要嘛完全在左側或右側。平均 O(n log n)，有序輸入時退化為 O(n²)（用線段樹求區間最小可穩定 O(n log n)）。展示了另一種「以最小值為支點」的思考。

```python solution title="以最矮柱子分治"
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        def solve(lo, hi):                    # 區間 [lo, hi] 內的最大矩形
            if lo > hi:
                return 0
            m = min(range(lo, hi + 1), key=lambda i: heights[i])   # 最矮柱子的位置
            across = heights[m] * (hi - lo + 1)                    # 跨越它：高度被它限制
            return max(across, solve(lo, m - 1), solve(m + 1, hi))

        return solve(0, len(heights) - 1)
```

## 解法比較

| 解法 | 時間 | 特點 |
|---|---|---|
| 枚舉區間 | O(n²) | 過渡 |
| 分治 | 平均 O(n log n) | 最小值為支點 |
| 兩次單調堆疊 | O(n) | 左右邊界分別求，最好解釋 |
| 一次單調堆疊 | O(n) | 彈出時結算，最精簡 |

## 知識遷移

- **「以每個元素為最值的最大區間」**：上一個/下一個更小（大）元素決定區間邊界。子陣列最小值之和（LeetCode 907）、子陣列最小乘積的最大值（LeetCode 1856）都用同一對邊界。
- **最大全 1 矩形**（LeetCode 85）：逐列累計每一行的連續 1 高度，每列都是一個直方圖，套用本題 → O(m·n)。
- **與 [[0042]] 的對偶**：接雨水找「兩側更高的牆」，本題找「兩側更矮的柱子」。
- **相關題目**：[[0739]]、[[0042]]、[[0011]]、[[0239]]。

```python test
s = Solution()
assert s.largestRectangleArea([2,1,5,6,2,3]) == 10
assert s.largestRectangleArea([2,4]) == 4
assert s.largestRectangleArea([0]) == 0
assert s.largestRectangleArea([1,1,1,1]) == 4
assert s.largestRectangleArea([6,2,5,4,5,1,6]) == 12
import random
random.seed(43)
for _ in range(200):
    h = [random.randint(0, 6) for _ in range(random.randint(1, 12))]
    exp = max(min(h[i:j+1]) * (j - i + 1) for i in range(len(h)) for j in range(i, len(h)))
    assert s.largestRectangleArea(h) == exp, h
```
