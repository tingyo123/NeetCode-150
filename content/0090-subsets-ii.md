---
summary: 子集 + 輸入有重複：排序後，在「枚舉下一個」回溯的同一層跳過與前一個相同的值；或把重複值視為一組，決定要取 0～k 個。
tags: [backtracking, subsets, deduplication]
---

## 題目本質

`nums` **可能含重複值**，回傳所有不重複的子集。

- `1 ≤ n ≤ 10`
- `[1,2,2] → [[],[1],[1,2],[1,2,2],[2],[2,2]]`

## 解法探索

### 從 [[0078]] 出發，重複在哪

把兩個 2 標成 `2a`、`2b`，[[0078]] 會產生 `[1,2a]` 與 `[1,2b]`、`[2a]` 與 `[2b]` 這些重複子集。

### 兩種去重視角

1. **同層去重**（與 [[0040]] 相同）：在「枚舉下一個」的決策樹中，同一層不要選兩次相同的值——第二次選的子樹是第一次的子集。
2. **把相同值當成一組**：值 2 出現 k 次，就決定「取 0、1、…、k 個 2」，而不是對每個 2 個別決定。

> [!key]
> 排序讓相同值相鄰，兩種視角都依賴這一點。同層去重的條件：`i > start and nums[i] == nums[i−1]`。

### 解法一：排序 + 同層跳過（核心解法）

```python solution title="同層去重"
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        nums.sort()
        res, path = [], []

        def dfs(start):
            res.append(path[:])
            for i in range(start, len(nums)):
                if i > start and nums[i] == nums[i - 1]:
                    continue                 # 同一層、相同的值：跳過
                path.append(nums[i])
                dfs(i + 1)
                path.pop()

        dfs(0)
        return res
```

### 解法二：選 / 不選，「不選」時跳過整組（核心解法）

在 [[0078]] 的二元決策版本中：選 `nums[i]` 後正常前進；**不選** `nums[i]` 時，也不能選與它相同的後續元素（否則「不選 2a、選 2b」就與「選 2a、不選 2b」重複），所以要跳過整段相同值。

```python solution title="不選則跳過所有相同值"
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        nums.sort()
        res, path = [], []

        def dfs(i):
            if i == len(nums):
                res.append(path[:])
                return
            path.append(nums[i])             # 選 nums[i]
            dfs(i + 1)
            path.pop()
            j = i
            while j < len(nums) and nums[j] == nums[i]:
                j += 1
            dfs(j)                           # 不選：連同後面所有相同值一起跳過

        dfs(0)
        return res
```

這等於規定：相同值總是「從前往後連續地選」——取 k 個 2 只有一種方式（前 k 個）。

### 解法三：迭代，只擴充上一輪新增的部分（補充解法）

逐步擴充法（[[0078]] 解法三）遇到重複值時，只對**上一輪新產生的子集**追加，否則會重複。

```python solution title="迭代擴充（重複時只擴充新增部分）"
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        nums.sort()
        res = [[]]
        new_start = 0
        for i, x in enumerate(nums):
            start = new_start if i > 0 and x == nums[i - 1] else 0
            new_start = len(res)
            res += [s + [x] for s in res[start:]]
        return res
```

### 複雜度

O(n · 2ⁿ) 最壞（無重複時），空間 O(n)。

## 解法比較

| 解法 | 去重依據 |
|---|---|
| 同層跳過 | 同一位置不放相同值 |
| 不選則跳整組 | 相同值只能「前綴式」選取 |
| 迭代只擴充新增 | 相同值的追加只接在上一輪的結果上 |

三者都依賴排序。

## 知識遷移

- [[0040]]：與本題的同層去重完全相同，只多了目標和與剪枝。
- [[0015]]：同一位置不選相同值的另一個應用。
- 全排列 II（LeetCode 47）：排列中的去重。
- **群組視角**在 DP 中稱為「多重背包」：每種物品有數量上限。

```python test
s = Solution()
norm = lambda r: sorted(sorted(x) for x in r)
assert norm(s.subsetsWithDup([1,2,2])) == norm([[],[1],[1,2],[1,2,2],[2],[2,2]])
assert norm(s.subsetsWithDup([0])) == [[],[0]]
import random, itertools
random.seed(59)
for _ in range(100):
    a = [random.randint(1, 3) for _ in range(random.randint(1, 7))]
    exp = sorted({tuple(sorted(c)) for r in range(len(a) + 1) for c in itertools.combinations(a, r)})
    got = s.subsetsWithDup(a[:])
    assert norm(got) == [list(e) for e in exp] and len(got) == len(exp), a
```
