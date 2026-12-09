---
summary: 排列中順序有意義，每一層要決定「這個位置放誰」，候選是所有尚未使用的元素；用 used 陣列（或原地交換）追蹤哪些已被放過。
tags: [backtracking, permutation, swap]
---

## 題目本質

給定**元素互異**的陣列 `nums`，回傳所有排列，順序不限。

- `1 ≤ n ≤ 6`
- `[1,2,3] → [[1,2,3],[1,3,2],[2,1,3],[2,3,1],[3,1,2],[3,2,1]]`

## 解法探索

### 與組合的關鍵差異

組合（[[0078]]）中 `[1,2]` 與 `[2,1]` 相同，所以強制「只往後選」來去重。排列中兩者**不同**，因此每一層都可以選**任何尚未使用**的元素——不再有 `start` 參數。

> [!key]
> 第 d 層決定「第 d 個位置放誰」，候選是 `nums` 中還沒被放進 path 的元素。深度 n 時得到一個完整排列。共 n·(n−1)·…·1 = n! 個葉節點。

需要追蹤「哪些元素已使用」：
- `used` 布林陣列（最通用，可處理重複元素的變形）；
- 原地交換：把已選的元素換到前面，`nums[:d]` 就是已放好的部分。

### 解法一：used 陣列回溯（核心解法）

```python solution title="used 陣列"
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        res, path = [], []
        used = [False] * len(nums)

        def dfs():
            if len(path) == len(nums):
                res.append(path[:])
                return
            for i, x in enumerate(nums):
                if used[i]:
                    continue
                used[i] = True
                path.append(x)
                dfs()
                path.pop()
                used[i] = False             # 回溯：兩個狀態都要還原

        dfs()
        return res
```

時間 O(n · n!)（n! 個排列，每個複製 O(n)，每個內部節點有 O(n) 的迴圈），空間 O(n)。

### 解法二：原地交換（核心解法）

#### 思路推導

把 `nums[0..d−1]` 視為「已放好的前綴」，`nums[d..n−1]` 為「未使用的候選」。第 d 層依序把每個候選 `nums[i]`（i ≥ d）交換到位置 d，遞迴到 d+1，回來後再交換回去。不需要 `used` 與 `path`。

```python solution title="原地交換"
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        res = []

        def dfs(d):
            if d == len(nums):
                res.append(nums[:])
                return
            for i in range(d, len(nums)):
                nums[d], nums[i] = nums[i], nums[d]   # 選 nums[i] 放在位置 d
                dfs(d + 1)
                nums[d], nums[i] = nums[i], nums[d]   # 還原

        dfs(0)
        return res
```

**限制**：產生的順序不是字典序；處理重複元素時去重較麻煩（需要每層用集合記錄已放過的值）。

### 解法三：插入法（補充解法）

從 `[[]]` 開始，每加入一個新元素，就把它插入現有每個排列的每個空隙（k 個元素有 k+1 個空隙）。迭代、易懂，對應 n! = n·(n−1)! 的遞推。

```python solution title="逐一插入"
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        perms = [[]]
        for x in nums:
            perms = [p[:k] + [x] + p[k:] for p in perms for k in range(len(p) + 1)]
        return perms
```

## 解法比較

| 解法 | 額外空間 | 字典序輸出 | 處理重複元素 |
|---|---|---|---|
| used 陣列 | O(n) | 是（若輸入已排序） | 易（LeetCode 47） |
| 原地交換 | O(1)（不計遞迴） | 否 | 需每層集合 |
| 插入法 | O(n·n!) 中間結果 | 否 | 難 |

## 知識遷移

- **排列 vs. 組合的模板差異**：組合用 `start` 只往後選；排列用 `used` 選所有未使用者。
- **含重複元素的排列**（LeetCode 47）：排序後，若 `nums[i] == nums[i−1]` 且 `nums[i−1]` **未被使用**，跳過——保證相同值按原順序使用，與 [[0040]] 的同層去重本質相同。
- **下一個排列**（LeetCode 31）：不回溯，直接用「從右找第一個下降點、交換、反轉後綴」產生字典序的下一個。
- [[0051]]：N 皇后本質上是在「每列放哪一行」的排列上加約束剪枝。
- [[0022]]、[[0017]]：其他形式的「每個位置放什麼」。

```python test
s = Solution()
norm = lambda r: sorted(map(tuple, r))
import itertools
for n in range(1, 7):
    a = list(range(n))
    got = s.permute(a[:])
    assert norm(got) == sorted(itertools.permutations(a)) and len(got) == len(set(map(tuple, got)))
assert norm(s.permute([0,1])) == [(0,1),(1,0)]
```
