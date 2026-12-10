---
summary: n 個節點的圖是樹 ⇔ 恰有 n−1 條邊且連通（等價於：無環且連通）；先檢查邊數，再用併查集（合併時發現同組即有環）或一次 DFS 檢查連通。
tags: [graph, tree, union find, DFS, cycle detection]
---

## 題目本質

`n` 個節點（0 到 n−1）與無向邊清單 `edges`，判斷這張圖是否構成一棵**樹**。

- `1 ≤ n ≤ 2000`，`0 ≤ len(edges) ≤ 5000`，無自環、無重邊
- `n=5, [[0,1],[0,2],[0,3],[1,4]] → True`
- `n=5, [[0,1],[1,2],[2,3],[1,3],[1,4]] → False`（1-2-3 成環）
- LeetCode 261 為付費題，NeetCode 上可免費練習。

## 解法探索

### 樹的等價定義

對於 n 個節點的無向圖，以下任兩個條件成立就能推出第三個：

1. 連通；
2. 無環；
3. 恰有 n − 1 條邊。

> [!key]
> 先檢查 `len(edges) == n − 1`（O(1) 排除大量情況）；在邊數正確的前提下，**連通 ⇔ 無環**，只需檢查其中一個。

為什麼？邊數恰為 n−1 時，若有環就能刪掉環上一條邊而保持連通，得到 n−2 條邊的連通圖——但 n 個節點的連通圖至少需要 n−1 條邊，矛盾。

### 解法一：邊數 + 併查集（核心解法）

依序加入每條邊：若兩端已在同一組，這條邊會形成環。邊數為 n−1 且沒有形成環，則必然連通（合併了 n−1 次，組數從 n 變成 1）。

```python solution title="併查集"
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return False                  # 兩端已連通：加入此邊會成環
            parent[ra] = rb
        return True
```

時間 O(n · α(n))，空間 O(n)。

### 解法二：邊數 + DFS 檢查連通（核心解法）

```python solution title="DFS 連通性"
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        if len(edges) != n - 1:
            return False
        graph = [[] for _ in range(n)]
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        seen, stack = {0}, [0]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in seen:
                    seen.add(v)
                    stack.append(v)
        return len(seen) == n                 # 邊數正確 + 連通 ⇒ 樹
```

時間 O(n + E)，空間 O(n + E)。

### 補充：不先檢查邊數時，DFS 如何找無向環

在無向圖中，每條邊會被兩端各看見一次，所以「遇到已造訪的鄰居」不一定是環——可能只是走回父節點。DFS 時記錄父節點，遇到**非父節點**的已造訪鄰居才是環。（題目保證無重邊，否則還需處理平行邊。）邊數檢查讓這些細節都不必處理。

```python solution title="DFS 找無向環（記錄父節點）"
class Solution:
    def validTree(self, n: int, edges: List[List[int]]) -> bool:
        graph = defaultdict(list)
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        seen = set()

        def has_cycle(u, parent):
            seen.add(u)
            for v in graph[u]:
                if v == parent:
                    continue                  # 走回父節點不是環
                if v in seen or has_cycle(v, u):
                    return True
            return False

        return not has_cycle(0, -1) and len(seen) == n   # 無環且連通
```

## 解法比較

| 解法 | 檢查內容 | 特點 |
|---|---|---|
| 邊數 + 併查集 | 無環 | 可處理邊陸續到來的情況 |
| 邊數 + DFS/BFS | 連通 | 直觀，需要建鄰接串列 |
| DFS 記錄父節點 | 無環 + 連通 | 不依賴邊數定理，最通用但細節多 |

## 知識遷移

- **利用圖論定理簡化檢查**：樹的等價條件、握手定理（度數和 = 2E）、歐拉路徑的度數條件（[[0332]]）。
- **併查集偵測無向環**：[[0684]]（找出造成環的那條邊）、Kruskal 最小生成樹（[[1584]]：跳過會成環的邊）。
- **相關題目**：[[0323]]（連通分量數）、[[0684]]、[[0207]]（有向環偵測需要三色）。

```python test
s = Solution()
assert s.validTree(5, [[0,1],[0,2],[0,3],[1,4]]) is True
assert s.validTree(5, [[0,1],[1,2],[2,3],[1,3],[1,4]]) is False
assert s.validTree(1, []) is True
assert s.validTree(2, []) is False
assert s.validTree(4, [[0,1],[2,3],[1,0]]) is False
assert s.validTree(4, [[0,1],[1,2],[2,0]]) is False
assert s.validTree(3, [[1,0],[2,0]]) is True
```
