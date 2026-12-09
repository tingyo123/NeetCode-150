---
summary: 總油量 ≥ 總消耗就一定有解；從某起點出發若在 j 處油量變負，則起點到 j 之間的任何站都不可能當起點，直接從 j+1 重新開始——一次掃描。
tags: [greedy, circular, prefix sum, elimination argument]
---

## 題目本質

環形路線上有 n 個加油站，`gas[i]` 是站 i 的油量，從站 i 開到站 i+1 需要 `cost[i]`。油箱無上限、起始為空。若能從某站出發順時針繞一圈回到起點，回傳該起點索引；否則回傳 −1。保證若有解則唯一。

- `1 ≤ n ≤ 10⁵`
- `gas=[1,2,3,4,5], cost=[3,4,5,1,2] → 3`；`gas=[2,3,4], cost=[3,4,3] → -1`

## 解法探索

### 化簡為淨收益

令 `d[i] = gas[i] − cost[i]`（在站 i 加油後開到下一站的淨油量變化）。從起點 s 出發可行 ⇔ 從 s 開始繞一圈的每個前綴和都 ≥ 0。

暴力：每個起點模擬一圈，O(n²)。

### 兩個關鍵事實

**事實一：若 `sum(d) < 0`，必然無解**——繞一圈的總油量不夠。

**事實二（淘汰論證）**：從 s 出發，第一次在站 j 出現油量 < 0。那麼 s 到 j 之間的**任何**站 k 都不可能是起點。

> [!key]
> 理由：從 s 走到 k 時油量 ≥ 0（j 之前都沒變負）。從 k 出發等於「以 0 油量從 k 開始」，不會比「帶著 ≥ 0 的油到達 k」更好；而後者在 j 處已經變負，前者在 j 處也必然變負。所以可以直接把起點跳到 j+1，整段 `[s, j]` 一次淘汰。

**事實三：若 `sum(d) ≥ 0`，最後剩下的候選起點一定可行**。被淘汰的每一段總和都是負的，而最後的起點 s 正好落在整體前綴和的最低點之後；嚴格證明見解法二的前綴和觀點。

### 解法一：一次掃描（核心解法）

```python solution title="貪婪一次掃描 O(n)"
class Solution:
    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:
        if sum(gas) < sum(cost):
            return -1
        start, tank = 0, 0
        for i in range(len(gas)):
            tank += gas[i] - cost[i]
            if tank < 0:                  # 從 start 到 i 都不可能是起點
                start = i + 1
                tank = 0
        return start
```

時間 O(n)，空間 O(1)。

### 解法二：最小前綴和的位置（補充解法）

從站 0 出發計算前綴和 `P[i] = d[0] + … + d[i−1]`。從 s 出發時，到達任何位置的油量是 `P[k] − P[s]`（繞回去時加上總和）。要讓所有這些值 ≥ 0，s 應選在 **P 最小的位置**——之後的前綴都不會比它更低。

```python solution title="最小前綴和"
class Solution:
    def canCompleteCircuit(self, gas: List[int], cost: List[int]) -> int:
        total, min_prefix, start = 0, 0, 0
        for i in range(len(gas)):
            total += gas[i] - cost[i]
            if total < min_prefix:            # 走到 i+1 前油量（從 0 出發的相對值）創新低
                min_prefix = total
                start = i + 1
        return start % len(gas) if total >= 0 else -1
```

這個視角給出了另一個清楚的正確性證明：前綴和曲線的最低點之後，曲線（繞一圈並加上 total ≥ 0）不會再低於起點。

## 解法比較

| 解法 | 想法 |
|---|---|
| 逐點模擬 | O(n²) |
| 淘汰掃描 | 失敗的整段都不可能是起點 |
| 最小前綴 | 從曲線最低點出發 |

兩者都是 O(n)，且本質相同：淘汰掃描中 `start` 最後停留的位置，正是前綴和最小值之後的位置。

## 知識遷移

- **淘汰論證**：證明某一整段候選都不可能是答案，就能一次跳過——[[0121]]（更低的買入點淘汰舊買點）、[[0011]]、[[0167]]。
- **環形問題的處理**：利用「總和」把環的約束轉化為一個全域條件（[[0213]] 是拆成兩個線性問題，LeetCode 918 是總和減去最小段）。
- **前綴和曲線**：很多「從哪裡開始」的問題可以畫成前綴和折線圖找最低點。

```python test
s = Solution()
assert s.canCompleteCircuit([1,2,3,4,5], [3,4,5,1,2]) == 3
assert s.canCompleteCircuit([2,3,4], [3,4,3]) == -1
assert s.canCompleteCircuit([5], [4]) == 0
assert s.canCompleteCircuit([3,1,1], [1,2,2]) == 0
assert s.canCompleteCircuit([5,1,2,3,4], [4,4,1,5,1]) == 4
random.seed(223)
for _ in range(300):
    n = random.randint(1, 7)
    g = [random.randint(0, 5) for _ in range(n)]; c = [random.randint(0, 5) for _ in range(n)]
    ok = []
    for st in range(n):
        t = 0; good = True
        for k in range(n):
            i = (st + k) % n; t += g[i] - c[i]
            if t < 0: good = False; break
        if good: ok.append(st)
    r = s.canCompleteCircuit(g, c)
    assert (r == -1 and not ok) or r in ok, (g, c, r, ok)
```
