---
summary: 每個元素只有「選」或「不選」兩種決定，n 個二元決策構成 2ⁿ 個葉節點的決策樹；回溯、逐步擴充、位元遮罩是走訪同一棵樹的三種方式。
tags: [backtracking, decision tree, bitmask, power set]
---

## 題目本質

給定**元素互異**的整數陣列 `nums`，回傳所有子集（冪集），不可重複，順序不限。

- `1 ≤ n ≤ 10`
- `[1,2,3] → [[],[1],[2],[1,2],[3],[1,3],[2,3],[1,2,3]]`

## 解法探索

### 輸出規模決定了下界

子集共 2ⁿ 個，平均長度 n/2，光是輸出就要 O(n·2ⁿ)。所以目標不是「更快」，而是**有系統地列舉，不重不漏**。

### 把列舉看成決策樹

依序處理每個元素，對它做一個決定：放進子集，或不放。

```diagram title="[1,2,3] 的決策樹（左＝選，右＝不選）"
                    []
           選1 /          \ 不選1
            [1]            []
          /     \        /     \
       [1,2]    [1]    [2]     []
       /  \     / \    / \     / \
 [1,2,3][1,2][1,3][1][2,3][2] [3] []     ← 8 個葉節點 = 8 個子集
```

> [!key]
> 每條根到葉的路徑是一組 n 個二元決策，對應唯一一個子集；所有路徑恰好覆蓋所有子集。**回溯 = 對這棵樹做 DFS**，用一個共享的 `path` 記錄目前的決策，返回時撤銷。

### 解法一：選 / 不選 回溯（核心解法）

```python solution title="二元決策回溯"
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        res, path = [], []

        def dfs(i):
            if i == len(nums):
                res.append(path[:])          # 必須複製：path 之後會被修改
                return
            path.append(nums[i])             # 選
            dfs(i + 1)
            path.pop()                       # 撤銷
            dfs(i + 1)                       # 不選

        dfs(0)
        return res
```

**`path[:]` 的重要性**：`res.append(path)` 會加入同一個串列物件的參考，最後所有結果都會變成空串列。

### 解法二：「下一個選誰」回溯（核心解法：組合型模板）

另一種決策樹：每個節點本身就是一個子集，它的孩子是「再加入一個**索引更大**的元素」。規定只往後選，保證每個集合只以遞增順序出現一次。

```python solution title="枚舉下一個元素（每個節點都是答案）"
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        res, path = [], []

        def dfs(start):
            res.append(path[:])              # 每個節點都是一個子集
            for i in range(start, len(nums)):
                path.append(nums[i])
                dfs(i + 1)                   # 只往後選，避免 [1,2] 與 [2,1] 重複
                path.pop()

        dfs(0)
        return res
```

這是**組合類回溯的通用模板**，[[0039]]、[[0040]]、[[0090]] 都由它改寫而來。

### 解法三：逐步擴充（補充解法）

從 `[[]]` 開始，每處理一個元素 x，把現有每個子集複製一份並加上 x。

```python solution title="迭代擴充"
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        res = [[]]
        for x in nums:
            res += [s + [x] for s in res]
        return res
```

### 解法四：位元遮罩（補充解法）

0 到 2ⁿ−1 的每個整數，其二進位表示恰好是一組選/不選決策：第 i 位為 1 代表選 `nums[i]`。

```python solution title="位元遮罩"
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        n = len(nums)
        res = []
        for mask in range(1 << n):            # 每個 n 位元整數對應一個子集
            res.append([nums[i] for i in range(n) if mask >> i & 1])   # 第 i 位為 1 就選 nums[i]
        return res
```

### 複雜度

所有解法皆為 O(n·2ⁿ) 時間（複製/建構每個子集）；遞迴深度 O(n)。

## 解法比較

| 解法 | 決策樹形狀 | 推廣到 |
|---|---|---|
| 選 / 不選 | 高度 n 的完全二元樹，答案在葉 | 0/1 背包式的搜尋 |
| 枚舉下一個 | 每個節點都是答案 | 組合、去重（[[0090]]）、剪枝 |
| 迭代擴充 | 無遞迴 | 簡單的冪集 |
| 位元遮罩 | 整數即決策 | 狀態壓縮 DP、集合枚舉 |

## 知識遷移

**回溯模板**

```python title="回溯通用骨架"
def backtrack(state):
    if is_solution(state):
        record(copy of state)
        (return if solutions are leaves)
    for choice in choices(state):
        if not valid(choice): continue      # 剪枝
        make(choice)
        backtrack(next state)
        undo(choice)                        # 回溯
```

設計回溯時的三個問題：**每一層在決定什麼？有哪些選擇？如何避免重複？**

- 含重複元素的子集：[[0090]]（排序 + 同層跳過相同值）。
- 固定大小 k 的組合（LeetCode 77）：`len(path) == k` 時記錄，可剪枝 `n − i < k − len(path)`。
- [[0039]]、[[0040]]：組合 + 目標和。
- [[0046]]：排列——順序有意義，選擇變成「所有未使用的元素」。

```python test
s = Solution()
norm = lambda r: sorted(sorted(x) for x in r)
assert norm(s.subsets([1,2,3])) == norm([[],[1],[2],[1,2],[3],[1,3],[2,3],[1,2,3]])
assert norm(s.subsets([0])) == [[],[0]]
r = s.subsets(list(range(8)))
assert len(r) == 256 and len({tuple(sorted(x)) for x in r}) == 256
```
