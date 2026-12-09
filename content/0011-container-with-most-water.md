---
summary: 面積受限於較矮的牆；移動較高的牆只會讓寬度變小、高度不增，所以每步都可以安全淘汰較矮的那一側。
tags: [two pointers, greedy, exchange argument]
---

## 題目本質

`height[i]` 是位置 i 的垂直線高度。選兩條線 `i < j` 與 x 軸組成容器，容量為 `(j − i) × min(height[i], height[j])`，求最大容量。

- `2 ≤ n ≤ 10⁵`，`0 ≤ height[i] ≤ 10⁴`
- `[1,8,6,2,5,4,8,3,7] → 49`（取 8 與 7，寬 7、高 7）

與 [[0042]] 不同：這裡只選兩條線，中間的線**不會阻擋**。

## 解法探索

### 兩個互相拉扯的因素

面積 = 寬 × 高。寬度在兩端最大，高度則取決於兩條線中較矮者。暴力枚舉所有配對 O(n²)，n = 10⁵ 時太慢。

從最寬的配對 `(0, n−1)` 開始，下一步要縮小寬度，**該捨棄哪一端？**

### 關鍵論證：較矮的一端已經「用到極限」

設 `height[l] ≤ height[r]`。考慮所有以 `l` 為左牆、右牆在 `(l, r)` 之間的配對 `(l, k)`：

- 寬度 `k − l < r − l`，嚴格變小；
- 高度 `min(height[l], height[k]) ≤ height[l] = min(height[l], height[r])`，不會變大。

> [!key]
> 所以 `l` 與任何更內側牆的組合，面積都不會超過目前的 `(l, r)`。**l 的最佳配對已經算過了**，可以永久淘汰 l。

反之，若移動較高的 `r`，新的高度仍被矮的 `l` 限制住，寬度又變小——不可能更好。因此**永遠移動較矮的一側**。

### 解法一：相向雙指標（核心解法）

#### 核心原理

不變量：所有「至少一端已被淘汰」的配對，其面積都不超過目前記錄的最大值。每步淘汰一條線，n−1 步後所有配對都已被隱式考慮。這是一種**交換論證（exchange argument）**：被跳過的配對都被證明不會優於已計算的某個配對。

```python solution title="雙指標 O(n)"
class Solution:
    def maxArea(self, height: List[int]) -> int:
        l, r = 0, len(height) - 1
        best = 0
        while l < r:
            h = min(height[l], height[r])
            best = max(best, (r - l) * h)
            if height[l] < height[r]:
                l += 1
            else:                 # 相等時移哪邊都可以：兩者的最佳配對都已算過
                r -= 1
        return best
```

**相等時怎麼辦？** 若 `height[l] == height[r]`，上述論證對兩端都成立——兩者與內側任何牆配對都不會更好，任選一側移動皆正確。

**常數優化（選用）**：移動後若新牆不比舊的矮牆高，面積必然更小，可以用 while 直接跳過。不改變漸近複雜度。

#### 複雜度

時間 O(n)，空間 O(1)。

### 過渡解法：暴力枚舉

```python solution title="暴力 O(n²)（僅供對照，大輸入會超時）"
class Solution:
    def maxArea(self, height: List[int]) -> int:
        n = len(height)
        return max((j - i) * min(height[i], height[j])
                   for i in range(n) for j in range(i + 1, n))
```

## 解法比較

| 解法 | 時間 | 空間 | 關鍵 |
|---|---|---|---|
| 暴力 | O(n²) | O(1) | 枚舉全部配對 |
| 雙指標 | O(n) | O(1) | 證明「較矮一端的最佳配對已算過」 |

**與 [[0042]] 雙指標的比較**：兩題都移動較矮的一側，但理由不同——
- 本題：較矮側與更內側的牆配對**不會更好**（淘汰論證）。
- 0042：較矮側的水位**已經確定**（結算論證）。

形式相同、證明不同，正是為什麼不能只背「移動較矮側」這個模板。

## 知識遷移

**通用思維**：對撞指標的正確性需要一個「淘汰論證」——說明被跳過的候選不可能更優。寫出這個論證，就能判斷雙指標是否適用。

**辨識線索**：答案是「一對位置」的函數，且某個因素（寬度）隨兩端距離單調變化，另一個因素（高度）由兩端中較差者決定。

**失效條件**：若面積公式改為 `(j−i) × max(h[i], h[j])` 或中間的牆會阻擋（變成 [[0042]]），淘汰論證不再成立。

**相關題目**：[[0167]]（有序陣列的淘汰論證）、[[0042]]、[[0084]]（最大矩形：所有中間柱都會限制高度，需要單調堆疊）。

```python test
s = Solution()
assert s.maxArea([1,8,6,2,5,4,8,3,7]) == 49
assert s.maxArea([1,1]) == 1
assert s.maxArea([4,3,2,1,4]) == 16
assert s.maxArea([1,2,1]) == 2
assert s.maxArea([0,0]) == 0
import random
random.seed(11)
for _ in range(200):
    h = [random.randint(0, 9) for _ in range(random.randint(2, 12))]
    exp = max((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i + 1, len(h)))
    assert s.maxArea(h) == exp, h
```
