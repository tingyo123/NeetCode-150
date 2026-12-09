---
summary: 每一格的水位 = min(左側最高, 右側最高) − 自身高度；雙指標的關鍵是「較矮的一側已足以決定該格水位」，因此可以只看一邊就結算。
tags: [two pointers, prefix max, monotonic stack]
---

## 題目本質

`height[i]` 是寬度 1 的柱子高度，求下雨後總共能接多少單位的水。

- `1 ≤ n ≤ 2×10⁴`，`0 ≤ height[i] ≤ 10⁵`
- 範例：`[0,1,0,2,1,0,1,3,2,1,2,1] → 6`；`[4,2,0,3,2,5] → 9`

```diagram title="height = [0,1,0,2,1,0,1,3,2,1,2,1]（██ 柱子，~~ 積水，共 6）"
                         ██
             ██ ~~ ~~ ~~ ██ ██ ~~ ██
       ██ ~~ ██ ██ ~~ ██ ██ ██ ██ ██ ██
i:  0  1  2  3  4  5  6  7  8  9  10 11
```

## 解法探索

### 從「整體」轉向「單格」

直接思考「一灘水的形狀」很難——水坑可能巢狀、可能跨好幾根柱子。換個粒度：**只看第 `i` 格上方能積多少水**。

水會從較低的一側流走，所以第 `i` 格的水面高度由「左邊最高的牆」和「右邊最高的牆」中**較矮的那一個**決定：

> [!key]
> `water[i] = max(0, min(leftMax[i], rightMax[i]) − height[i])`，其中 `leftMax[i] = max(height[0..i])`、`rightMax[i] = max(height[i..n-1])`。

（把 `i` 自己包含在 max 中，就保證結果 ≥ 0，不必再取 `max(0, ·)`。）

整題化為：**對每個位置，快速取得左右兩側的最大值**。接下來三種解法，只是用不同方式回答這個查詢。

### 解法一：每格向兩側掃描（過渡解法）

對每個 `i` 直接往左右掃出最大值，O(n²)。它暴露的瓶頸是：相鄰位置的 `leftMax` 被反覆重算，但 `leftMax[i] = max(leftMax[i−1], height[i])` 有明顯的遞推關係。

### 解法二：前後綴最大值陣列（核心解法）

#### 思路推導

既然 `leftMax` 可以從左往右遞推、`rightMax` 可以從右往左遞推，就各掃一遍預先算好，最後再掃一遍結算。

#### 核心原理

`leftMax[i] = max(leftMax[i−1], h[i])`，`rightMax[i] = max(rightMax[i+1], h[i])`。三次線性掃描，每格的答案直接套公式。這是「**預處理前綴/後綴資訊，把 O(n) 查詢變 O(1)**」的典型手法。

#### 程式實作

```python solution title="前後綴最大值 O(n) / O(n)"
class Solution:
    def trap(self, height: List[int]) -> int:
        n = len(height)
        left_max, right_max = [0] * n, [0] * n
        left_max[0] = height[0]
        for i in range(1, n):
            left_max[i] = max(left_max[i - 1], height[i])
        right_max[-1] = height[-1]
        for i in range(n - 2, -1, -1):
            right_max[i] = max(right_max[i + 1], height[i])
        return sum(min(left_max[i], right_max[i]) - height[i] for i in range(n))
```

#### 複雜度

時間 O(n)（三次掃描），空間 O(n)（兩個輔助陣列）。

### 解法三：雙指標（核心解法：去掉 O(n) 空間）

#### 思路推導

公式只需要 `min(leftMax, rightMax)`，**不需要兩者都精確**。設左右指標 `l < r`，目前已知 `lmax = max(h[0..l])`、`rmax = max(h[r..n-1])`。

假設 `lmax < rmax`。對位置 `l` 而言：

- 它真正的 `leftMax[l]` 就是 `lmax`（已精確）。
- 它真正的 `rightMax[l]` 是 `max(h[l..n-1])` ≥ `rmax` > `lmax`——我們不知道確切值，但**知道它比 `lmax` 大**。

所以 `min(leftMax[l], rightMax[l]) = lmax`，位置 `l` 可以立即結算為 `lmax − h[l]`，然後 `l` 右移。對稱地，`lmax ≥ rmax` 時結算右側。

> [!tip]
> 直覺版：水位由短板決定。哪一側的已知最大值較矮，那一側當前位置的短板就已確定——另一側再怎麼未知，也只會更高。

#### 核心原理

不變量：`l` 左邊與 `r` 右邊的格子都已正確結算；`lmax`、`rmax` 分別是 `[0..l]`、`[r..n-1]` 的最大值。每步移動較矮的一側，結算量由上面的論證保證正確。指標相遇時每格恰好結算一次。

#### 程式實作

```python solution title="雙指標 O(n) / O(1)"
class Solution:
    def trap(self, height: List[int]) -> int:
        l, r = 0, len(height) - 1
        lmax = rmax = 0
        water = 0
        while l < r:
            lmax = max(lmax, height[l])     # 先把自己納入，結算量必為非負
            rmax = max(rmax, height[r])
            if lmax < rmax:                  # 左側短板已確定
                water += lmax - height[l]
                l += 1
            else:                            # 右側短板已確定（相等時任選一側皆可）
                water += rmax - height[r]
                r -= 1
        return water
```

**實作陷阱**

- 先更新 `lmax/rmax` 再結算，否則可能加上負值。
- 迴圈條件用 `l < r`：相遇的那格必是全域最高點之一，不積水，不需處理。

#### Dry Run（`[4,2,0,3,2,5]`）

| l | r | lmax | rmax | 動作 | water |
|---|---|---|---|---|---|
| 0 | 5 | 4 | 5 | 4<5，結算 l=0：4−4=0 | 0 |
| 1 | 5 | 4 | 5 | 結算 l=1：4−2=2 | 2 |
| 2 | 5 | 4 | 5 | 結算 l=2：4−0=4 | 6 |
| 3 | 5 | 4 | 5 | 結算 l=3：4−3=1 | 7 |
| 4 | 5 | 4 | 5 | 結算 l=4：4−2=2 | 9 |

#### 複雜度

時間 O(n)、空間 O(1)。

### 解法四：單調堆疊（補充解法：換個切法）

前面三種是**按列（垂直）**累加；單調堆疊是**按層（水平）**累加：一灘水由「左牆—凹底—右牆」構成，遇到右牆時才結算。

維護高度**遞減**的索引堆疊。當 `h[i]` 比堆頂高，堆頂就是凹底 `bottom`；彈出後新堆頂是左牆 `left`，`i` 是右牆。這一層水的高度為 `min(h[left], h[i]) − h[bottom]`，寬度 `i − left − 1`。

```python solution title="單調遞減堆疊 O(n)"
class Solution:
    def trap(self, height: List[int]) -> int:
        stack = []                      # 索引，對應高度遞減
        water = 0
        for i, h in enumerate(height):
            while stack and height[stack[-1]] < h:
                bottom = stack.pop()
                if not stack:           # 沒有左牆，水會流走
                    break
                left = stack[-1]
                depth = min(height[left], h) - height[bottom]
                water += depth * (i - left - 1)
            stack.append(i)
        return water
```

時間 O(n)（每個索引進出堆疊各一次）、空間 O(n)。它的學習價值在於「**下一個更大元素**」的結構：與 [[0739]]、[[0084]] 同源。

## 解法比較

| 解法 | 時間 | 空間 | 累加方向 | 關鍵思想 |
|---|---|---|---|---|
| 逐格掃描 | O(n²) | O(1) | 垂直 | 單格公式 |
| 前後綴陣列 | O(n) | O(n) | 垂直 | 遞推預處理 |
| 雙指標 | O(n) | O(1) | 垂直 | 只需確定短板 |
| 單調堆疊 | O(n) | O(n) | 水平 | 左牆—凹底—右牆 |

演進關係：逐格掃描 →（消除重算）前後綴陣列 →（只需 min，不需兩者精確）雙指標。單調堆疊是另一條獨立路線，當題目變成「需要知道每一灘水的邊界」或推廣到其他「最近更大元素」問題時更有用。面試首選雙指標，但先講前後綴陣列更容易說清楚正確性。

## 知識遷移

**通用思維**
- **改變結算粒度**：整體形狀複雜時，改問「單一位置的貢獻」，再找每個位置所需資訊的快速取得方式。
- **前綴/後綴預處理**：需要「i 左側所有元素的某種彙總」時，先遞推出來。[[0238]] 用的是前後綴乘積。
- **雙指標的正確性來自「某一側的答案已確定」**：[[0011]] 也是移動較矮的一側，但理由不同——那題是「較矮側再配任何更內側的牆都不會更好」。

**辨識線索**：答案取決於「左側最大 / 右側最大」「左邊第一個更大 / 右邊第一個更大」。

**變形**
- 二維版本（LeetCode 407 Trapping Rain Water II）：左右兩側推廣成「四周邊界」，雙指標推廣為**最小堆從外圍往內灌水**——依然是「當前最矮的邊界已決定其鄰格水位」。
- 只問最大的一灘水 → 單調堆疊更自然，因為它顯式找到每一灘水的邊界。

**相關題目**
- [[0011]]：同樣是左右夾逼、移動較矮的一側，比較兩題的正確性論證。
- [[0084]]：單調堆疊找左右第一個更矮的柱子，與本題的堆疊解法對偶。
- [[0739]]：單調堆疊「下一個更大元素」的最純粹形態。
- [[0238]]：前後綴預處理的另一個應用。

```python test
s = Solution()
assert s.trap([0,1,0,2,1,0,1,3,2,1,2,1]) == 6
assert s.trap([4,2,0,3,2,5]) == 9
assert s.trap([1]) == 0
assert s.trap([5,4,3,2,1]) == 0
assert s.trap([1,2,3,4,5]) == 0
assert s.trap([5,0,5]) == 5
assert s.trap([2,0,1,0,3]) == 5
import random
random.seed(1)
def brute(h):
    return sum(min(max(h[:i+1]), max(h[i:])) - h[i] for i in range(len(h)))
for _ in range(300):
    h = [random.randint(0, 6) for _ in range(random.randint(1, 15))]
    assert s.trap(h) == brute(h), h
```
