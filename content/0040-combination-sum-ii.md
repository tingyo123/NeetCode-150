---
summary: 輸入有重複、每個元素只能用一次——排序後在「同一層」跳過與前一個相同的值，就能保證不產生重複組合，又不誤刪「同一組合中用兩個相同值」的情況。
tags: [backtracking, combination, deduplication, sorting]
---

## 題目本質

`candidates` **可能含重複值**，找出所有和為 `target` 的組合；**每個元素最多使用一次**；結果不可有重複組合。

- `1 ≤ len(candidates) ≤ 100`，`1 ≤ candidates[i] ≤ 50`，`1 ≤ target ≤ 30`
- `candidates=[10,1,2,7,6,1,5], target=8 → [[1,1,6],[1,2,5],[1,7],[2,6]]`

## 解法探索

### 重複從哪裡來

排序後為 `[1,1,2,5,6,7,10]`。若把兩個 1 當作不同元素 `1a`、`1b`，`[1a,7]` 與 `[1b,7]` 是兩條不同的搜尋路徑，卻產生相同的組合。

但不能簡單地「禁止使用兩個 1」——`[1,1,6]` 是合法答案。

### 區分「同一層」與「不同層」

在 [[0078]] 的「枚舉下一個」決策樹中：
- **不同層**選相同值 = 組合中真的有兩個該值（`1a` 然後 `1b`）→ 合法。
- **同一層**選相同值 = 在同一個位置放「另一個 1」，其後所有可能性與放「第一個 1」完全相同 → 重複。

> [!key]
> 排序後，在同一層的 for 迴圈中，若 `i > start` 且 `nums[i] == nums[i−1]`，跳過。
> `i > start` 確保只在**同一層的第二次以後**跳過；同一層的第一次（`i == start`）總是允許，這讓「下一層接著選相同值」成為可能。

```diagram title="[1,1,2] 的第一層（start=0）"
i=0  選 1a → 子樹會包含 [1a,1b,…] 與 [1a,2,…]
i=1  1b == 1a 且 i > start → 跳過（它的子樹是 i=0 子樹的子集）
i=2  選 2
```

### 解法一：排序 + 同層去重回溯（核心解法）

```python solution title="同層去重回溯"
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        candidates.sort()
        res, path = [], []

        def dfs(start, remain):
            if remain == 0:
                res.append(path[:])
                return
            for i in range(start, len(candidates)):
                if i > start and candidates[i] == candidates[i - 1]:
                    continue                     # 同層相同值：跳過
                x = candidates[i]
                if x > remain:
                    break                        # 排序後剪枝
                path.append(x)
                dfs(i + 1, remain - x)           # 每個元素只能用一次
                path.pop()

        dfs(0, target)
        return res
```

#### 複雜度

最壞 O(2ⁿ · n)（每個元素選或不選，加上複製），但 target ≤ 30 與排序剪枝讓實際搜尋量很小。空間 O(n)。

### 解法二：依值計數的回溯（補充解法）

先用 `Counter` 壓縮成「(值, 次數)」，每一層決定某個值要用 0、1、…、count 次。這樣根本不會產生同值不同位置的重複，去重是結構性的。

```python solution title="值計數回溯"
class Solution:
    def combinationSum2(self, candidates: List[int], target: int) -> List[List[int]]:
        items = sorted(Counter(candidates).items())
        res, path = [], []

        def dfs(i, remain):
            if remain == 0:
                res.append(path[:])
                return
            if i == len(items) or items[i][0] > remain:
                return
            v, c = items[i]
            dfs(i + 1, remain)                   # 用 0 次
            used = 0
            while used < c and v * (used + 1) <= remain:
                used += 1
                path.append(v)
                dfs(i + 1, remain - v * used)    # 用 used 次
            for _ in range(used):
                path.pop()

        dfs(0, target)
        return res
```

### 過渡解法：結果去重

不處理重複，把每個組合轉為排序元組放進集合。正確但會浪費大量時間在重複分支上（例如 100 個 1 時分支爆炸），不可行。

## 解法比較

| 解法 | 去重時機 | 效率 |
|---|---|---|
| 結果集合去重 | 事後 | 重複分支全部搜尋 |
| 同層跳過 | 搜尋中 | 重複分支不展開 |
| 值計數 | 結構上不產生 | 同上，邏輯更顯式 |

## 知識遷移

**同層去重是回溯去重的通用技巧**：只要「輸入有重複 + 結果要求不重複」，就排序後在同一層跳過相同值。

- [[0090]]：子集版本，完全相同的去重。
- [[0015]]：3Sum 的外層與雙指標去重是同一原則（同一位置不選相同值）。
- 全排列 II（LeetCode 47）：排列版本，條件變成 `nums[i] == nums[i−1] and not used[i−1]`。
- [[0039]]：無重複輸入、可重複使用。

```python test
s = Solution()
norm = lambda r: sorted(sorted(x) for x in r)
assert norm(s.combinationSum2([10,1,2,7,6,1,5], 8)) == [[1,1,6],[1,2,5],[1,7],[2,6]]
assert norm(s.combinationSum2([2,5,2,1,2], 5)) == [[1,2,2],[5]]
assert s.combinationSum2([1]*30, 30) == [[1]*30]
assert s.combinationSum2([3], 2) == []
import random, itertools
random.seed(53)
for _ in range(100):
    c = [random.randint(1, 5) for _ in range(random.randint(1, 8))]
    t = random.randint(1, 12)
    exp = sorted({tuple(sorted(x)) for r in range(1, len(c) + 1) for x in itertools.combinations(c, r) if sum(x) == t})
    got = norm(s.combinationSum2(c[:], t))
    assert got == [list(e) for e in exp] and len(got) == len(set(map(tuple, got))), (c, t)
```
