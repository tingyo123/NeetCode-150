---
summary: 用 k 次跳躍能到達的位置是一段連續區間；這是隱式的 BFS 分層——掃描目前這一層時記錄下一層的最遠邊界，走到本層邊界時跳躍次數加一。
tags: [greedy, BFS levels, reachability]
---

## 題目本質

`nums[i]` 為位置 i 的最大跳躍長度，保證能到達最後一個索引。求到達最後一個索引的**最少跳躍次數**。

- `1 ≤ n ≤ 10⁴`，`0 ≤ nums[i] ≤ 1000`
- `[2,3,1,1,4] → 2`（0 → 1 → 4）；`[2,3,0,1,4] → 2`

## 解法探索

### 最少步數 = BFS

把每個位置看成節點，從 i 可以到 `i+1 .. i+nums[i]`。最少跳躍次數就是無權圖的最短路徑 → BFS。但每個節點有最多 1000 條邊，直接 BFS 是 O(n · max)。

### 每一層都是連續區間

延續 [[0055]] 的觀察：

> [!key]
> 恰好用 k 次跳躍能「首次」到達的位置，構成一段**連續區間** `[start_k, end_k]`，且 `start_{k+1} = end_k + 1`。
> 第 k+1 層的右邊界 = 第 k 層所有位置的 `i + nums[i]` 最大值。

所以不需要佇列：掃描第 k 層的區間時，順便計算下一層的最遠邊界 `farthest`；走到本層邊界 `end` 時，代表本層掃描完畢，跳躍次數加一，`end = farthest`。

```diagram title="[2,3,1,1,4]"
層 0: [0]        → farthest = 0 + 2 = 2
層 1: [1, 2]     → farthest = max(1+3, 2+1) = 4
層 2: [3, 4]     ← 包含終點，答案 2
```

### 解法一：隱式 BFS 分層（核心解法）

```python solution title="貪婪分層 O(n)"
class Solution:
    def jump(self, nums: List[int]) -> int:
        jumps = 0
        end = 0                                 # 目前這一層的右邊界
        farthest = 0                            # 下一層的右邊界
        for i in range(len(nums) - 1):          # 不需要從最後一格再跳
            farthest = max(farthest, i + nums[i])
            if i == end:                        # 本層掃描完：必須再跳一次
                jumps += 1
                end = farthest
                if end >= len(nums) - 1:
                    break
        return jumps
```

**為什麼迴圈到 `n − 2`？** 若掃描到最後一格且它恰好是某層的邊界，會多算一次跳躍。到達最後一格時不需要再跳。

時間 O(n)，空間 O(1)。

### 解法二：DP（過渡解法）

`dp[j] = min(dp[i] + 1)`，對所有能跳到 j 的 i。O(n · max(nums))，最壞 10⁷。正確但慢，而且沒有利用「層是連續區間」的結構。

```python solution title="DP O(n · max)"
class Solution:
    def jump(self, nums: List[int]) -> int:
        n = len(nums)
        dp = [0] + [n] * (n - 1)
        for i in range(n):
            for j in range(i + 1, min(n, i + nums[i] + 1)):
                if dp[i] + 1 < dp[j]:
                    dp[j] = dp[i] + 1
        return dp[-1]
```

### 補充：為什麼貪婪是對的

「每一層選能跳最遠的那個位置」並不是在做選擇——我們從未決定具體從哪個位置跳。演算法只是在計算每一層的範圍，這與 BFS 完全等價，正確性來自 BFS（第一次到達即最短）。這是理解許多「貪婪」演算法的好方法：**它其實是某個精確演算法在特殊結構下的高效實作**。

## 知識遷移

- **隱式 BFS 分層**：當每層是一段連續區間時，可以用兩個邊界代替佇列。
- 灌溉花園的最少水龍頭（LeetCode 1326）、影片拼接（LeetCode 1024）：先轉成「從每個位置最遠能覆蓋到哪」，再套本題。
- **相關題目**：[[0055]]（可達性）、[[0127]]、[[0994]]（顯式 BFS 分層）。

```python test
s = Solution()
assert s.jump([2,3,1,1,4]) == 2
assert s.jump([2,3,0,1,4]) == 2
assert s.jump([0]) == 0
assert s.jump([1,2]) == 1
assert s.jump([1,1,1,1]) == 3
assert s.jump([10,1,1,1]) == 1
random.seed(211)
for _ in range(300):
    n = random.randint(1, 10)
    a = [random.randint(1, 3) for _ in range(n)]
    dp = [0] + [10**9] * (n - 1)
    for i in range(n):
        for j in range(i + 1, min(n, i + a[i] + 1)): dp[j] = min(dp[j], dp[i] + 1)
    assert s.jump(a) == dp[-1]
```
