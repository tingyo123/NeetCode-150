---
summary: 與 Course Schedule 同一張圖，只是要輸出拓撲順序：Kahn 演算法出隊的順序本身就是一個合法順序；DFS 則是後序完成順序的反轉。有環時回傳空陣列。
tags: [graph, topological sort, Kahn, DFS postorder]
---

## 題目本質

與 [[0207]] 相同的輸入（`[a, b]` 表示修 a 前須先修 b），回傳**任一**能修完所有課的順序；不可能時回傳空陣列。

- `1 ≤ numCourses ≤ 2000`
- `n=2, [[1,0]] → [0,1]`；`n=4, [[1,0],[2,0],[3,1],[3,2]] → [0,1,2,3] 或 [0,2,1,3]`；`n=1, [] → [0]`

## 解法探索

### 從「判斷」到「構造」

[[0207]] 的兩種方法都隱含了一個順序：

- **Kahn**：節點出隊時，它的所有前置都已經出隊了 → 出隊順序就是合法順序。
- **DFS**：一個節點的後序完成時間晚於它所有後繼（依賴它的課）→ 後序的**反轉**使每條邊 `u → v` 都是 u 在 v 之前。

> [!key]
> 拓撲順序 = Kahn 的出隊序列 = DFS 後序的反轉。有環時，Kahn 會少輸出一些節點；DFS 會遇到灰色節點。

### 解法一：Kahn 演算法（核心解法）

```python solution title="Kahn 出隊順序"
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)
            indeg[a] += 1
        q = deque(i for i in range(numCourses) if indeg[i] == 0)
        order = []
        while q:
            u = q.popleft()
            order.append(u)
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return order if len(order) == numCourses else []
```

時間 O(V + E)，空間 O(V + E)。

若題目要求**字典序最小**的拓撲序，把佇列換成最小堆積即可（每次取可修的課中編號最小者）。

### 解法二：DFS 後序反轉（核心解法）

#### 為什麼後序反轉是拓撲序

對每條邊 `u → v`（u 是 v 的前置）：
- 若 DFS 先到 u：v 會在 u 的遞迴中完成，v 的完成時間早於 u；
- 若 DFS 先到 v：無環時 v 無法走回 u，所以 v 完成後 u 才會被造訪，v 仍然先完成。

兩種情況都是 **v 先完成、u 後完成**。把完成順序反轉，u 就排在 v 前面。

```python solution title="DFS 三色 + 後序反轉"
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        graph = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            graph[b].append(a)
        state = [0] * numCourses               # 0 白、1 灰、2 黑
        post = []

        def dfs(u):
            state[u] = 1
            for v in graph[u]:
                if state[v] == 1:
                    return False               # 環
                if state[v] == 0 and not dfs(v):
                    return False
            state[u] = 2
            post.append(u)                     # 後序：所有依賴它的課都已完成
            return True

        for i in range(numCourses):
            if state[i] == 0 and not dfs(i):
                return []
        return post[::-1]
```

## 解法比較

| 解法 | 順序來源 | 額外能力 |
|---|---|---|
| Kahn | 出隊序列 | 易改成字典序最小（堆積）、分層求學期數 |
| DFS | 後序反轉 | 自然地與環偵測、強連通分量（Tarjan/Kosaraju）結合 |

## 知識遷移

- **拓撲排序的應用**：建置系統（Make、套件依賴）、試算表儲存格重算、課程規劃、DAG 上的 DP（必須依拓撲序處理）。
- [[0269]]：先從單字對中萃取邊，再套用本題。
- **DAG 上的最長路徑 / DP**：依拓撲序鬆弛，O(V + E)——[[0329]] 的矩陣遞增路徑可視為隱式 DAG 上的最長路徑。
- **相關題目**：[[0207]]、[[0269]]、[[0329]]。

```python setup
def valid_order(n, pre, order):
    if sorted(order) != list(range(n)): return False
    pos = {c: i for i, c in enumerate(order)}
    return all(pos[b] < pos[a] for a, b in pre)
```

```python test
s = Solution()
assert s.findOrder(2, [[1,0]]) == [0,1]
assert valid_order(4, [[1,0],[2,0],[3,1],[3,2]], s.findOrder(4, [[1,0],[2,0],[3,1],[3,2]]))
assert s.findOrder(1, []) == [0]
assert s.findOrder(2, [[0,1],[1,0]]) == []
assert valid_order(3, [], s.findOrder(3, []))
assert s.findOrder(3, [[0,1],[1,2],[2,0]]) == []
random.seed(83)
for _ in range(100):
    n = random.randint(1, 8)
    perm = list(range(n)); random.shuffle(perm)
    pre = []
    for _ in range(random.randint(0, 12)):
        i, j = sorted(random.sample(range(n), 2)) if n > 1 else (0, 0)
        if i != j and [perm[j], perm[i]] not in pre: pre.append([perm[j], perm[i]])
    assert valid_order(n, pre, s.findOrder(n, pre)), (n, pre)
```
