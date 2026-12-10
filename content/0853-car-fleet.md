---
summary: 車不能超車，所以只看「抵達終點所需時間」：依位置從近終點往回看，若後車的時間 ≤ 前方車隊的時間，它會被擋住併入；否則形成新車隊。
tags: [sorting, stack, monotonic]
---

## 題目本質

`n` 輛車在單線道上駛向 `target`，第 i 輛位置 `position[i]`、速度 `speed[i]`。**不能超車**：追上前車後以前車速度並排行駛，成為同一車隊。在終點恰好追上也算同一車隊。求抵達終點的車隊數。

- `1 ≤ n ≤ 10⁵`，`0 < target ≤ 10⁶`，位置互異且 `< target`
- `target=12, position=[10,8,0,5,3], speed=[2,4,1,1,3] → 3`

## 解法探索

### 化簡：只需要「抵達時間」

若沒有其他車，車 i 抵達終點需要 `time[i] = (target − position[i]) / speed[i]`。

車隊的形成只跟「後車能否在終點前追上前車」有關：後車追上前車 ⇔ 後車的單獨抵達時間 ≤ 前車的抵達時間（兩者的路線是同一條線，若後車更早到終點，途中必然相遇）。

而前車本身可能已被更前方的車擋住，所以它真正的抵達時間是它所屬車隊「領頭車」的時間。

### 依位置排序，從最靠近終點的車往回看

最靠近終點的車沒有任何阻擋，它是一個車隊的領頭。往回看下一輛車：

- 若它的時間 ≤ 目前車隊領頭的時間 → 會追上，併入，**不改變**車隊的抵達時間。
- 若它的時間 > 領頭的時間 → 追不上，**形成新車隊**，自己成為新領頭。

> [!key]
> 從終點往回掃描，「車隊領頭」的抵達時間嚴格遞增；每輛車只要和**最近的**領頭比較。

### 解法一：排序 + 堆疊（核心解法）

堆疊存放各車隊領頭的時間，堆疊大小即答案。

```python solution title="排序 + 堆疊 O(n log n)"
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        cars = sorted(zip(position, speed), reverse=True)   # 由近終點到遠
        stack = []                                          # 各車隊（領頭）的抵達時間
        for p, s in cars:
            t = (target - p) / s
            if not stack or t > stack[-1]:                  # 追不上前方車隊
                stack.append(t)
            # 否則 t <= stack[-1]：併入前方車隊，不需記錄
        return len(stack)
```

因為只與堆頂比較、只推入不彈出，其實只需一個變數記錄「最近的領頭時間」：

```python solution title="只保留最近領頭時間"
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        fleets, lead = 0, 0.0
        for p, s in sorted(zip(position, speed), reverse=True):
            t = (target - p) / s
            if t > lead:
                fleets += 1
                lead = t
        return fleets
```

**浮點數比較**：時間是有理數，`t > lead` 的比較可能受浮點誤差影響。若擔心，可用交叉相乘比較 `(target−p1)·s2` 與 `(target−p2)·s1`（全為整數）。本題資料範圍內浮點數足夠精確。

#### 複雜度

排序 O(n log n)，掃描 O(n)，空間 O(n)。

### 補充：為什麼歸類為「堆疊」

NeetCode 的寫法是近到遠掃描，每輛車都把時間推入堆疊，若新推入的時間 ≤ 次頂（前方車隊），就把它彈掉（併入前方車隊）。這等同於上面的「堆疊只保留嚴格遞增的領頭時間」——堆疊中的時間從底到頂嚴格遞增，是一個**單調堆疊**，與 [[0739]] 同構。由於只需要和最近的領頭比較，堆疊可以壓縮成一個變數。

```python solution title="單調堆疊寫法"
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        stack = []                            # 各車隊領頭的到達時間（由底到頂嚴格遞增）
        for p, s in sorted(zip(position, speed), reverse=True):   # 由近到遠
            stack.append((target - p) / s)
            if len(stack) >= 2 and stack[-1] <= stack[-2]:
                stack.pop()                   # 會追上前方車隊：併入，不成為新車隊
        return len(stack)
```

## 知識遷移

- **化繁為簡：找出決定結果的單一量**。複雜的追車物理被化簡為「抵達時間」的比較，與 [[0011]] 中把容器化簡為「寬 × 短板」相似。
- **排序 + 單調結構**：先按一個維度排序，再在另一個維度上維護單調性。[[0056]]、[[0435]]（區間依端點排序）、[[1899]] 都屬此類。
- **相關題目**：[[0739]]（單調堆疊）、[[0084]]、車隊 II（LeetCode 1776，求每輛車何時追上前車，需要真正的單調堆疊與彈出）。

```python test
s = Solution()
assert s.carFleet(12, [10,8,0,5,3], [2,4,1,1,3]) == 3
assert s.carFleet(10, [3], [3]) == 1
assert s.carFleet(100, [0,2,4], [4,2,1]) == 1
assert s.carFleet(10, [6,8], [3,2]) == 2
assert s.carFleet(10, [0,4,2], [2,1,3]) == 1
import random
from fractions import Fraction
random.seed(41)
def brute(target, pos, spd):
    cars = sorted(zip(pos, spd), reverse=True); times = []
    for p, sp in cars:
        t = Fraction(target - p, sp)
        if times and t <= times[-1]: continue
        times.append(t)
    return len(times)
for _ in range(200):
    target = random.randint(5, 30)
    pos = random.sample(range(target), random.randint(1, min(8, target)))
    spd = [random.randint(1, 5) for _ in pos]
    assert s.carFleet(target, pos, spd) == brute(target, pos, spd)
```
