---
summary: 每個數可重複使用，所以遞迴時「下一個起點仍是自己」；只往後選避免排列重複；排序後一旦超過目標就 break，剪掉整段分支。
tags: [backtracking, combination, unbounded, pruning]
---

## 題目本質

`candidates` **元素互異**，找出所有和為 `target` 的組合；**同一個數可以無限次使用**。組合不可重複（`[2,2,3]` 與 `[2,3,2]` 視為同一個）。

- `1 ≤ len(candidates) ≤ 30`，`2 ≤ candidates[i] ≤ 40`，`1 ≤ target ≤ 40`
- 保證答案組合數 < 150
- `candidates=[2,3,6,7], target=7 → [[2,2,3],[7]]`

## 解法探索

### 如何避免「排列」重複

若每一層都允許選任何候選數，`2→2→3`、`2→3→2`、`3→2→2` 都會出現。解法與 [[0078]] 的「枚舉下一個」一樣：

> [!key]
> 規定組合中的元素按候選陣列的**索引非遞減**排列：選了 `candidates[i]` 之後，下一層只能從索引 `i` 開始選（不是 `i+1`——因為可以重複使用自己）。

如此每個多重集合只會以唯一一種順序被產生。

### 剪枝

所有數都是正數，所以「剩餘目標」只會遞減。若先把 candidates 排序，一旦 `candidates[i] > remain`，後面更大的數也都不可能——直接 `break`。

### 解法一：回溯（核心解法）

```python solution title="回溯 + 排序剪枝"
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        candidates.sort()
        res, path = [], []

        def dfs(start, remain):
            if remain == 0:
                res.append(path[:])
                return
            for i in range(start, len(candidates)):
                x = candidates[i]
                if x > remain:
                    break                        # 已排序：後面都更大
                path.append(x)
                dfs(i, remain - x)               # 傳 i 而非 i+1：可重複使用
                path.pop()

        dfs(0, target)
        return res
```

#### 複雜度

設 T = target、M = min(candidates)。決策樹深度最多 T/M，分支最多 n，最壞約 O(n^(T/M))（實際受剪枝大幅限制）。每個答案複製 O(T/M)。空間 O(T/M)（遞迴深度）。

### 解法二：選 / 不選（補充解法）

對 `candidates[i]`：要嘛「再選一次 i」（停在 i），要嘛「不再選 i」（前進到 i+1）。與 [[0078]] 解法一的二元決策對應，只是「選」之後索引不前進。

```python solution title="二元決策（可重複選）"
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        res, path = [], []

        def dfs(i, remain):
            if remain == 0:
                res.append(path[:])
                return
            if i == len(candidates) or remain < 0:
                return
            path.append(candidates[i])
            dfs(i, remain - candidates[i])       # 再選一次 i
            path.pop()
            dfs(i + 1, remain)                   # 不再選 i

        dfs(0, target)
        return res
```

### 補充：與完全背包的關係

若只問「組合數」而不需列出（[[0518]] Coin Change II），回溯會爆炸，應改用 DP：`dp[t] += dp[t − c]`，外層迴圈遍歷硬幣以避免排列重複——與本題「索引非遞減」的去重思想完全相同。

## 解法比較

| 解法 | 去重方式 | 剪枝 |
|---|---|---|
| 枚舉下一個（start=i） | 索引非遞減 | 排序後 break |
| 選 / 不選 | 決策順序固定 | `remain < 0` 返回 |
| DP（只計數） | 外層遍歷物品 | 不需列舉 |

## 知識遷移

**組合回溯的參數對照**

| 題目 | 可重複使用 | 輸入有重複 | 下一層起點 | 去重 |
|---|---|---|---|---|
| [[0078]] 子集 | 否 | 否 | `i + 1` | — |
| 本題 | 是 | 否 | `i` | — |
| [[0040]] | 否 | 是 | `i + 1` | 同層跳過相同值 |
| [[0090]] | 否 | 是 | `i + 1` | 同層跳過相同值 |

- 組合總和 III（LeetCode 216）：限定 k 個數、從 1–9 選。
- 組合總和 IV（LeetCode 377）：順序不同視為不同 → 其實是排列計數，DP 外層改為遍歷目標值。
- [[0322]]、[[0518]]：同一題型的最佳化與計數版本。

```python test
s = Solution()
norm = lambda r: sorted(sorted(x) for x in r)
assert norm(s.combinationSum([2,3,6,7], 7)) == [[2,2,3],[7]]
assert norm(s.combinationSum([2,3,5], 8)) == [[2,2,2,2],[2,3,3],[3,5]]
assert s.combinationSum([2], 1) == []
assert norm(s.combinationSum([7,3,2], 18)) == norm(s.combinationSum([2,3,7], 18))
assert len(s.combinationSum([2,3,5], 8)) == 3
```
