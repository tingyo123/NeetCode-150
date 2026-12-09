---
summary: 堆疊的每一個「狀態」只由它的底部決定，所以可以在每層同時記錄「從底部到這層的最小值」；pop 時最小值自動回到上一層的狀態。
tags: [stack, design, prefix min]
---

## 題目本質

設計支援 `push(val)`、`pop()`、`top()`、`getMin()` 的堆疊，**四個操作皆 O(1)**。

- `pop`、`top`、`getMin` 只會在非空時呼叫
- 最多 3×10⁴ 次操作，值為 32 位元整數

## 解法探索

### 只存一個 min 變數為何不夠

push 時更新 `min = min(min, val)` 很容易。問題在 pop：如果彈出的恰好是最小值，**新的最小值是多少？** 單一變數已遺失了這個資訊，重新掃描是 O(n)。

### 堆疊的特殊性質

堆疊只能從頂端修改，所以「目前堆疊的內容」永遠是**某個歷史時刻的完整前綴**。pop 之後，堆疊恰好回到 push 那個元素之前的狀態。

> [!key]
> 若每一層都記錄「從底部到這一層的最小值」（前綴最小值），那麼 pop 後新的堆頂所記錄的值，就是新的最小值——無需重算。

這和 [[0042]]、[[0121]] 的前綴最值是同一件事，只是發生在一個會伸縮的序列上。

### 解法一：每層存 (值, 當前最小值)（核心解法）

```python solution title="成對儲存"
class MinStack:
    def __init__(self):
        self.stack = []                          # (val, 到此層為止的最小值)

    def push(self, val: int) -> None:
        cur_min = min(val, self.stack[-1][1]) if self.stack else val
        self.stack.append((val, cur_min))

    def pop(self) -> None:
        self.stack.pop()

    def top(self) -> int:
        return self.stack[-1][0]

    def getMin(self) -> int:
        return self.stack[-1][1]
```

所有操作 O(1)；空間 O(n)（每個元素多存一個數）。

### 解法二：輔助最小值堆疊（補充解法：省空間）

只有在 `val ≤ 目前最小值` 時才推入輔助堆疊；pop 時若彈出的值等於輔助堆疊頂，輔助堆疊也彈出。當大量元素都比最小值大時，輔助堆疊很小。

```python solution title="輔助堆疊"
class MinStack:
    def __init__(self):
        self.stack = []
        self.mins = []

    def push(self, val: int) -> None:
        self.stack.append(val)
        if not self.mins or val <= self.mins[-1]:   # 必須用 <=：重複的最小值都要記錄
            self.mins.append(val)

    def pop(self) -> None:
        if self.stack.pop() == self.mins[-1]:
            self.mins.pop()

    def top(self) -> int:
        return self.stack[-1]

    def getMin(self) -> int:
        return self.mins[-1]
```

**為何用 `<=` 而不是 `<`？** push `0, 0` 後 pop 一次，最小值仍應為 0。若用 `<`，輔助堆疊只記錄一個 0，第一次 pop 就把它彈掉，錯誤。

### 解法三：差值編碼，O(1) 額外空間（補充解法）

只存一個 `min` 變數，堆疊中存 `val − min`（推入前的 min）。若差值為負，代表這個元素刷新了最小值，pop 時可以用 `min − 差值` 還原上一個最小值。在 Python 中整數無上限所以安全；在 C++/Java 中差值可能溢位，需用 `long`。

```python solution title="差值編碼"
class MinStack:
    def __init__(self):
        self.stack = []
        self.min = None

    def push(self, val: int) -> None:
        if not self.stack:
            self.stack.append(0)
            self.min = val
        else:
            self.stack.append(val - self.min)
            if val < self.min:
                self.min = val                   # 差值 < 0 代表此處刷新了最小值

    def pop(self) -> None:
        d = self.stack.pop()
        if d < 0:
            self.min -= d                        # 還原：舊 min = 新 min − 差值
        if not self.stack:
            self.min = None

    def top(self) -> int:
        d = self.stack[-1]
        return self.min if d < 0 else self.min + d

    def getMin(self) -> int:
        return self.min
```

## 解法比較

| 解法 | 額外空間 | 優點 | 注意事項 |
|---|---|---|---|
| 成對儲存 | n | 最簡單、最不易錯 | — |
| 輔助堆疊 | ≤ n | 實務上常更省 | 重複最小值要用 `<=` |
| 差值編碼 | O(1) | 空間最省 | 溢位、可讀性差 |

## 知識遷移

- **「可撤銷」操作的資訊保存**：堆疊式的修改可以靠「每層存快照」做到 O(1) 撤銷。可撤銷的併查集、回溯中的狀態還原（[[0079]]）是同一想法。
- **Max Stack**（LeetCode 716）需要額外支援 `popMax`（刪除中間元素），單純前綴最值不夠，需要雙向串列 + 有序結構。
- **用兩個堆疊實作佇列**（LeetCode 232）；**最小值佇列** = 兩個 Min Stack 組成的佇列，是滑動視窗最小值的另一種解法（對照 [[0239]] 的單調佇列）。

```python test
ms = MinStack()
ms.push(-2); ms.push(0); ms.push(-3)
assert ms.getMin() == -3
ms.pop()
assert ms.top() == 0 and ms.getMin() == -2
ms = MinStack()
ms.push(0); ms.push(1); ms.push(0)
assert ms.getMin() == 0
ms.pop()
assert ms.getMin() == 0
import random
random.seed(31)
for _ in range(30):
    ms = MinStack(); ref = []
    for _ in range(80):
        if ref and random.random() < 0.4:
            ms.pop(); ref.pop()
        else:
            v = random.randint(-5, 5); ms.push(v); ref.append(v)
        if ref:
            assert ms.top() == ref[-1] and ms.getMin() == min(ref)
```
