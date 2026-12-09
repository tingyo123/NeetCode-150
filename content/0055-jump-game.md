---
summary: 能到達的位置一定是一段從 0 開始的連續前綴；只要維護「目前最遠可達位置」，掃描時若某個 i 超出它就卡住了，否則用 i + nums[i] 擴展。
tags: [greedy, reachability, dynamic programming]
---

## 題目本質

從索引 0 出發，`nums[i]` 是在位置 i 時**最多**可以往前跳的步數。判斷能否到達最後一個索引。

- `1 ≤ n ≤ 10⁴`，`0 ≤ nums[i] ≤ 10⁵`
- `[2,3,1,1,4] → True`；`[3,2,1,0,4] → False`（無論如何都會停在索引 3，那裡步數為 0）

## 解法探索

### DP 的想法

`can[i]` = 能否到達 i。`can[j] = True` 若存在 i < j 使 `can[i]` 且 `i + nums[i] ≥ j`。直接做是 O(n²)，最壞 10⁸。

### 可達集合的結構

關鍵觀察：

> [!key]
> 若 i 可達，則 `[i, i + nums[i]]` 中的每個位置都可達（從 i 少跳一點即可）。由歸納可知，**可達位置的集合永遠是一段前綴 `[0, reach]`**。

所以不需要記錄每個位置是否可達，只要記錄一個數字 `reach`（最遠可達位置）：

- 掃描 i = 0, 1, 2, …：若 `i > reach`，i 不可達，之後也都不可達 → False；
- 否則 i 可達，`reach = max(reach, i + nums[i])`；
- 若 `reach ≥ n − 1` → True。

### 解法一：最遠可達位置（核心解法）

```python solution title="貪婪 O(n) / O(1)"
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        reach = 0
        for i, step in enumerate(nums):
            if i > reach:
                return False                     # 卡在 reach 之前，到不了 i
            reach = max(reach, i + step)
            if reach >= len(nums) - 1:
                return True
        return True
```

時間 O(n)，空間 O(1)。

### 解法二：從終點往回推（補充解法）

維護 `goal`：目前「只要能到這裡就能到終點」的最左位置，初始為 n−1。從右往左掃描，若 `i + nums[i] ≥ goal`，表示從 i 能跳到 goal，那麼 i 就成為新的 goal。最後判斷 `goal == 0`。

```python solution title="反向更新目標"
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        goal = len(nums) - 1
        for i in range(len(nums) - 2, -1, -1):
            if i + nums[i] >= goal:
                goal = i                         # 能到 i 就能到終點
        return goal == 0
```

正確性：位置 i 是「好位置」⇔ 從 i 能跳到某個好位置。從 i 能到達的是區間 `[i, i + nums[i]]`，而 goal 是 i 右側最近的好位置，所以 i 是好位置 ⇔ `i + nums[i] ≥ goal`。這個「從終點往回推」的視角與 [[0134]] 找起點的方式相似。

### 過渡：O(n²) DP

```python solution title="DP O(n²)（對照用）"
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        n = len(nums)
        can = [False] * n
        can[0] = True
        for i in range(n):
            if not can[i]:
                continue
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                can[j] = True
        return can[-1]
```

## 解法比較

| 解法 | 時間 | 關鍵 |
|---|---|---|
| DP | O(n · max(nums)) | 每個可達點展開 |
| 最遠可達 | O(n) | 可達集合是前綴 |
| 反向目標 | O(n) | 好位置的最左端 |

## 知識遷移

- **貪婪 = 發現狀態可以被壓縮**：DP 的 n 個布林值被壓縮成一個數字 `reach`，因為它們有「前綴」結構。
- [[0045]]：求最少跳躍次數——在「最遠可達」上加入分層（BFS 的視角）。
- 跳躍遊戲 III（LeetCode 1306）：可以往左或往右跳固定步數 → 圖上的 BFS/DFS。
- 跳躍遊戲 VII（LeetCode 1871）：可跳區間 + 不可落地的位置 → 滑動視窗 / 前綴和。

```python test
s = Solution()
assert s.canJump([2,3,1,1,4]) is True
assert s.canJump([3,2,1,0,4]) is False
assert s.canJump([0]) is True
assert s.canJump([0,1]) is False
assert s.canJump([2,0,0]) is True
assert s.canJump([1,0,1,0]) is False
random.seed(199)
for _ in range(300):
    a = [random.randint(0, 3) for _ in range(random.randint(1, 10))]
    can = [False] * len(a); can[0] = True
    for i in range(len(a)):
        if can[i]:
            for j in range(i + 1, min(len(a), i + a[i] + 1)): can[j] = True
    assert s.canJump(a) == can[-1]
```
