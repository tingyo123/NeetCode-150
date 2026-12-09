---
summary: 每一天都在「等待」第一個更高的溫度；把還在等待的日子放在堆疊中，溫度必然遞減——新的一天會一次解決所有比它冷的等待者。
tags: [monotonic stack, next greater element]
---

## 題目本質

`temperatures[i]` 為第 i 天氣溫，回傳 `answer[i]`：要等幾天才會出現**嚴格更高**的溫度；不會出現則為 0。

- `1 ≤ n ≤ 10⁵`，`30 ≤ temperatures[i] ≤ 100`
- `[73,74,75,71,69,72,76,73] → [1,1,4,2,1,1,0,0]`

## 解法探索

### 從等待者的角度看

暴力法對每天往後找，O(n²)。換個角度：從左往右掃描，維護「**還沒找到更暖日子**」的那些天。

新的一天 j 到來時：
- 任何「還在等待、且溫度 < `t[j]`」的日子 i，答案就是 `j − i`——j 是它遇到的**第一個**更暖的日子（因為它在 j 之前一直在等）。
- 解決之後它們不再需要被追蹤。

還在等待的日子有什麼結構？若 `i1 < i2` 都在等待，則 `t[i1] ≥ t[i2]`——否則 i2 到來時 i1 早就被解決了。

> [!key]
> 等待中的日子，溫度由舊到新**單調不增**。新的一天只需從**最新**的等待者開始比較，逐一解決較冷者，遇到不比它冷的就停——這正是堆疊的操作方式（單調堆疊）。

### 解法一：單調遞減堆疊（核心解法）

```python solution title="單調堆疊 O(n)"
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        ans = [0] * len(temperatures)
        stack = []                                # 等待中的日子（索引），溫度單調不增
        for j, t in enumerate(temperatures):
            while stack and temperatures[stack[-1]] < t:
                i = stack.pop()
                ans[i] = j - i                    # j 是 i 的第一個更暖日
            stack.append(j)                       # j 開始等待
        return ans                                # 留在堆疊中的日子答案保持 0
```

#### Dry Run（前 7 天）

| j | t | 解決 | 堆疊（溫度） |
|---|---|---|---|
| 0 | 73 | — | [73] |
| 1 | 74 | 0→1 | [74] |
| 2 | 75 | 1→1 | [75] |
| 3 | 71 | — | [75,71] |
| 4 | 69 | — | [75,71,69] |
| 5 | 72 | 4→1, 3→2 | [75,72] |
| 6 | 76 | 5→1, 2→4 | [76] |

#### 複雜度

每個索引入堆、出堆各最多一次 → **攤銷 O(n)**，即使內層有 while。空間 O(n)。

### 解法二：從右往左跳躍（補充解法）

從右往左計算。對位置 i，從 `j = i+1` 開始：若 `t[j] > t[i]` 就是答案；否則直接跳到 `j + ans[j]`（j 的下一個更暖日）——因為 j 到 `j+ans[j]` 之間的日子都不比 `t[j]` 暖，也就不比 `t[i]` 暖。若 `ans[j] = 0`，表示 j 之後沒有更暖的日子，i 也不會有。

```python solution title="利用已算出的答案跳躍"
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        n = len(temperatures)
        ans = [0] * n
        for i in range(n - 2, -1, -1):
            j = i + 1
            while temperatures[j] <= temperatures[i]:
                if ans[j] == 0:                   # j 之後沒有更暖的日子
                    j = None
                    break
                j += ans[j]                       # 跳到 j 的下一個更暖日
            if j is not None:
                ans[i] = j - i
        return ans
```

時間 O(n)（攤銷），額外空間 O(1)。這個解法展示了**單調堆疊的「隱式版本」**：答案陣列本身構成了指向「下一個更大元素」的鏈。

## 解法比較

| 解法 | 時間 | 額外空間 | 視角 |
|---|---|---|---|
| 暴力 | O(n²) | O(1) | 每天往後找 |
| 單調堆疊 | O(n) | O(n) | 等待者被新來的一天解決 |
| 右往左跳躍 | O(n) | O(1) | 利用已知答案跳過 |

## 知識遷移

**單調堆疊模板：下一個更大元素（Next Greater Element）**

```python title="下一個更大元素模板"
stack = []                       # 存索引，對應值單調遞減
for j, x in enumerate(a):
    while stack and a[stack[-1]] < x:
        i = stack.pop()
        nge[i] = j               # x 是 a[i] 的下一個更大元素
    stack.append(j)
```

四種變體：下一個/上一個 × 更大/更小，只需改比較方向與掃描方向。

**辨識線索**：「往右（或左）第一個比我大/小的元素」「被擋住之前能看到多遠」。

**相關題目**
- [[0084]]：每根柱子向左右延伸到「第一個更矮的柱子」——需要上一個與下一個更小元素。
- [[0042]]：單調堆疊按層累加雨水。
- [[0853]]：按位置排序後，用堆疊合併車隊。
- [[0239]]：單調佇列 = 單調堆疊 + 左端出界。
- 股票跨度（LeetCode 901）：上一個更大元素的線上版本。

```python test
s = Solution()
assert s.dailyTemperatures([73,74,75,71,69,72,76,73]) == [1,1,4,2,1,1,0,0]
assert s.dailyTemperatures([30,40,50,60]) == [1,1,1,0]
assert s.dailyTemperatures([30,60,90]) == [1,1,0]
assert s.dailyTemperatures([50]) == [0]
assert s.dailyTemperatures([70,70,70]) == [0,0,0]
import random
random.seed(37)
for _ in range(200):
    t = [random.randint(30, 40) for _ in range(random.randint(1, 15))]
    exp = []
    for i in range(len(t)):
        exp.append(next((j - i for j in range(i + 1, len(t)) if t[j] > t[i]), 0))
    assert s.dailyTemperatures(t) == exp
```
