---
summary: `*` 讓「未閉合左括號數」不再是一個數而是一個範圍 [lo, hi]；掃描時更新範圍，hi < 0 代表右括號太多必敗，lo 截在 0 以下無意義；結束時 lo == 0 即可。
tags: [greedy, parentheses, range tracking, dynamic programming]
---

## 題目本質

字串只含 `(`、`)`、`*`，其中 `*` 可以當作 `(`、`)` 或空字串。判斷是否能讓它成為有效括號字串。

- `1 ≤ len(s) ≤ 100`
- `"()" → True`；`"(*)" → True`；`"(*))" → True`；`")(" → False`

## 解法探索

### 回顧：只有一種括號時

[[0020]] 的特例：用計數器 `open` 表示「目前未閉合的左括號數」。有效 ⇔ 掃描過程中 `open` 不會變負，且結束時為 0。

### `*` 帶來分支

每個 `*` 有三種選擇，回溯是 3ⁿ。但注意：我們只關心 `open` 的值，而每個 `*` 只會讓 `open` 變成 `+1`、`−1` 或 `+0`。

> [!key]
> 不追蹤每種選擇，而是追蹤 `open` **所有可能值的範圍** `[lo, hi]`：
> - `(`：`lo += 1`、`hi += 1`；
> - `)`：`lo −= 1`、`hi −= 1`；
> - `*`：`lo −= 1`（當作 `)`）、`hi += 1`（當作 `(`）。
>
> 若 `hi < 0`：即使把所有 `*` 都當作 `(`，右括號仍然太多 → 失敗。
> `lo` 若變成負數，截為 0：負數的 open 是非法狀態，不需要考慮。
> 結束時若 `lo == 0`，存在一種選法使 open 恰好為 0 → 成功。

**為什麼範圍內的每個值都可以達到？** 每個 `*` 讓可能值的集合向兩邊各擴展 1，`(`、`)` 讓它整體平移，所以可能值始終是一段連續整數（扣除被截掉的負數部分）。

### 解法一：範圍追蹤（核心解法）

```python solution title="貪婪 [lo, hi] O(n) / O(1)"
class Solution:
    def checkValidString(self, s: str) -> bool:
        lo = hi = 0                           # 未閉合左括號數的可能範圍
        for ch in s:
            if ch == "(":
                lo += 1
                hi += 1
            elif ch == ")":
                lo -= 1
                hi -= 1
            else:
                lo -= 1
                hi += 1
            if hi < 0:
                return False                  # 右括號過多，無法補救
            lo = max(lo, 0)                   # 負數狀態無效
        return lo == 0
```

時間 O(n)，空間 O(1)。

### 解法二：DP（補充解法：思路的嚴謹版本）

`dp[i][k]` = 處理完前 i 個字元後，未閉合左括號數能否恰好為 k。這就是解法一在追蹤的集合，只是顯式地存下每個值。O(n²)。

```python solution title="可能值集合 DP"
class Solution:
    def checkValidString(self, s: str) -> bool:
        possible = {0}
        for ch in s:
            nxt = set()
            for k in possible:
                if ch in "(*":
                    nxt.add(k + 1)
                if ch in ")*" and k > 0:
                    nxt.add(k - 1)
                if ch == "*":
                    nxt.add(k)
            possible = nxt
            if not possible:
                return False
        return 0 in possible
```

把這個集合畫出來，會發現它永遠是連續的區間——這就是解法一的由來：**當 DP 的狀態集合有簡單的結構時，可以只存它的邊界**。

### 補充：兩個堆疊

分別用堆疊存 `(` 與 `*` 的**索引**。遇到 `)` 優先配對 `(`，沒有再用 `*`。最後剩下的 `(` 需要用**位置在它之後**的 `*` 當 `)` 來配對（從兩個堆疊頂端一一比較索引）。O(n)，思路直觀。

```python solution title="兩個索引堆疊"
class Solution:
    def checkValidString(self, s: str) -> bool:
        opens, stars = [], []                 # 尚未配對的 '(' 與 '*' 的索引
        for i, ch in enumerate(s):
            if ch == "(":
                opens.append(i)
            elif ch == "*":
                stars.append(i)
            elif opens:
                opens.pop()                   # ')' 優先配對 '('
            elif stars:
                stars.pop()                   # 沒有 '(' 才拿 '*' 當 '('
            else:
                return False
        while opens and stars:                # 剩下的 '(' 要靠「在它之後」的 '*' 當 ')'
            if opens.pop() > stars.pop():
                return False
        return not opens
```

## 解法比較

| 解法 | 時間 | 想法 |
|---|---|---|
| 回溯 | O(3ⁿ) | 枚舉每個 `*` |
| 集合 DP | O(n²) | 追蹤所有可能的 open 值 |
| 範圍 [lo, hi] | O(n) | 集合是連續區間，只存邊界 |
| 雙堆疊 | O(n) | 配對 + 位置檢查 |

## 知識遷移

- **狀態集合 → 邊界**：[[0055]] 把可達集合壓縮成 `reach`；本題把可能值集合壓縮成 `[lo, hi]`。
- **括號題的計數視角**：[[0022]]（生成時以 open/close 計數剪枝）、[[0020]]（多種括號需要堆疊）。
- 最少新增使括號有效（LeetCode 921）、最少刪除（LeetCode 1249）：同樣用 open 計數，在變負時記錄需要的修正。

```python test
s = Solution()
for t, exp in [("()",True),("(*)",True),("(*))",True),(")(",False),("*",True),("(",False),
               ("((*)",True),("(((*)",False),("*)",True),("(*()",True),("**((",False),
               ("(*))(",False)]:
    assert s.checkValidString(t) is exp, t
import itertools
random.seed(229)
for _ in range(300):
    t = "".join(random.choice("()*") for _ in range(random.randint(1, 8)))
    stars = [i for i, c in enumerate(t) if c == "*"]
    exp = False
    for choice in itertools.product(("(", ")", ""), repeat=len(stars)):
        u = list(t)
        for i, c in zip(stars, choice): u[i] = c
        bal = 0; ok = True
        for c in u:
            if c == "(": bal += 1
            elif c == ")": bal -= 1
            if bal < 0: ok = False; break
        if ok and bal == 0: exp = True; break
    assert s.checkValidString(t) == exp, t
```
