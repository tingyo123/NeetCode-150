---
summary: 能修完所有課 ⇔ 先修關係構成的有向圖沒有環；用 Kahn 演算法（不斷移除入度為 0 的節點）或 DFS 三色標記偵測環。
tags: [graph, topological sort, cycle detection, Kahn, DFS]
---

## 題目本質

共有 `numCourses` 門課（0 到 n−1），`prerequisites[i] = [a, b]` 表示修 a 之前必須先修 b。判斷能否修完所有課程。

- `1 ≤ numCourses ≤ 2000`，`0 ≤ len(prerequisites) ≤ 5000`，關係不重複
- `n=2, [[1,0]] → True`；`n=2, [[1,0],[0,1]] → False`

## 解法探索

### 建模成有向圖

每門課是節點，`[a, b]` 是一條有向邊 `b → a`（b 是 a 的前置）。能修完所有課 ⇔ 存在一個修課順序，使每條邊都從前面指向後面 ⇔ 圖存在**拓撲排序** ⇔ **圖中沒有有向環**。

（若有環 a → b → … → a，環上每門課都要先修另一門環上的課，永遠無法開始。）

### 兩種偵測環的方式

1. **Kahn 演算法（BFS）**：入度為 0 的課沒有任何前置，可以先修。修完後移除它的出邊，可能讓新的課入度變 0。重複直到沒有入度為 0 的課。若所有課都被移除，則無環。
2. **DFS 三色標記**：走訪時若遇到「正在目前遞迴路徑上」的節點，代表有回邊，即有環。

### 解法一：Kahn 演算法（核心解法）

> [!key]
> 環上的每個節點入度永遠 ≥ 1（環上的前一個節點永遠不會被移除），所以它們永遠不會進入佇列。被處理的節點數 < n ⇔ 存在環。

```python solution title="Kahn 拓撲排序"
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)                  # b -> a
            indeg[a] += 1
        q = deque(i for i in range(numCourses) if indeg[i] == 0)
        taken = 0
        while q:
            u = q.popleft()
            taken += 1
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:               # v 的所有前置都已修完
                    q.append(v)
        return taken == numCourses
```

時間 O(V + E)，空間 O(V + E)。

### 解法二：DFS 三色標記（核心解法）

#### 為什麼需要三種狀態

只用「已造訪」兩種狀態不夠：在有向圖中，遇到一個已造訪的節點，它可能是**在其他分支中已經處理完畢**（沒有環，例如菱形 a→b→d、a→c→d），也可能是**目前遞迴路徑上的祖先**（有環）。

- 白（0）：未造訪；
- 灰（1）：在目前的遞迴堆疊上；
- 黑（2）：已完成，且確定從它出發不會遇到環。

遇到灰色節點 ⇔ 有回邊 ⇔ 有環。

```python solution title="DFS 三色"
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            graph[b].append(a)
        state = [0] * numCourses                # 0 白、1 灰、2 黑

        def has_cycle(u):
            state[u] = 1
            for v in graph[u]:
                if state[v] == 1:
                    return True                 # 回邊：環
                if state[v] == 0 and has_cycle(v):
                    return True
            state[u] = 2                        # 完成：之後遇到它可直接略過
            return False

        return not any(state[i] == 0 and has_cycle(i) for i in range(numCourses))
```

黑色節點確保每個節點只被完整探索一次，時間 O(V + E)。遞迴深度最多 V = 2000，在 LeetCode 環境中可接受。

## 解法比較

| 解法 | 方式 | 優點 |
|---|---|---|
| Kahn | BFS 剝洋蔥 | 無遞迴；順便得到拓撲順序（[[0210]]）；可得「學期數」（分層） |
| DFS 三色 | 找回邊 | 可以找出環上的節點；後序反轉即拓撲順序 |

## 知識遷移

**拓撲排序的辨識線索**：依賴關係、先後順序、「A 必須在 B 之前」、建置系統、排程。

- [[0210]]：輸出一個合法順序。
- [[0269]]：從字典順序推導字母之間的依賴邊，再拓撲排序。
- 平行課程（LeetCode 1136）：Kahn 分層 BFS 的層數 = 最少學期數。
- **無向圖找環**不需要三色：只要遇到非父節點的已造訪節點即有環，或用併查集（[[0684]]、[[0261]]）。

```python test
s = Solution()
assert s.canFinish(2, [[1,0]]) is True
assert s.canFinish(2, [[1,0],[0,1]]) is False
assert s.canFinish(1, []) is True
assert s.canFinish(3, [[1,0],[2,1],[0,2]]) is False
assert s.canFinish(4, [[1,0],[2,0],[3,1],[3,2]]) is True
assert s.canFinish(3, [[0,0]]) is False
assert s.canFinish(5, [[1,4],[2,4],[3,1],[3,2]]) is True
```
