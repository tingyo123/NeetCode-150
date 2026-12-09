---
summary: 樹加一條邊恰好形成一個環；依序用併查集加入邊，第一條「兩端早已連通」的邊就在環上，而且它是環上最後出現的邊——正是題目要的答案。
tags: [graph, union find, cycle detection]
---

## 題目本質

一棵有 n 個節點（1 到 n）的樹，被多加了一條邊，得到含 n 條邊的無向圖 `edges`。找出一條可以刪除、使圖重新成為樹的邊；若有多個答案，回傳**在 `edges` 中最後出現**的那一條。

- `3 ≤ n ≤ 1000`，無重邊
- `[[1,2],[1,3],[2,3]] → [2,3]`；`[[1,2],[2,3],[3,4],[1,4],[1,5]] → [1,4]`

## 解法探索

### 結構：恰好一個環

樹上任兩點之間恰有一條路徑，多加一條邊 `(u, v)` 會與原本 u 到 v 的路徑形成**恰好一個環**。刪除環上**任一條**邊都能恢復成樹，所以答案是「環上最後出現在 edges 中的邊」。

### 依序加邊

> [!key]
> 依 `edges` 的順序逐一加入。前面的邊不會形成環；某條邊 `(a, b)` 加入時，若 a、b **已經連通**，這條邊就會封閉一個環——而且它是這個環上最後被加入的邊（環上其他邊都已在它之前加入），也就是環上在 edges 中最後出現的邊。

「判斷兩點是否已連通 + 合併」正是併查集的兩個操作。

### 解法一：併查集（核心解法）

```python solution title="併查集"
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        parent = list(range(len(edges) + 1))      # 節點編號 1..n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return [a, b]                     # 已連通：此邊封閉了環
            parent[ra] = rb
        return []
```

時間 O(n · α(n))，空間 O(n)。

### 解法二：DFS 找環上的邊（補充解法）

先建圖，DFS 找出環上的所有節點（記錄父節點，遇到非父的已造訪節點時沿父指標回溯出整個環），再從 `edges` 尾端往前找第一條兩端都在環上的邊。O(n)，但實作較繁瑣。

```python solution title="DFS 找環 + 從尾端挑邊"
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        n = len(edges)
        graph = [[] for _ in range(n + 1)]
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        parent = [0] * (n + 1)
        seen = [False] * (n + 1)
        cycle = set()

        def dfs(u, p):
            seen[u] = True
            parent[u] = p
            for v in graph[u]:
                if v == p:
                    continue
                if seen[v]:                       # 找到環：沿父指標從 u 回到 v
                    x = u
                    cycle.add(v)
                    while x != v:
                        cycle.add(x)
                        x = parent[x]
                    return True
                if dfs(v, u):
                    return True
            return False

        dfs(1, 0)
        for a, b in reversed(edges):
            if a in cycle and b in cycle:
                return [a, b]
        return []
```

注意「兩端都在環上」的邊必然是環上的邊：環只有一個，且題目無重邊，環上相鄰兩點之間唯一的邊就是環邊；而非相鄰的環上兩點之間若有邊，會形成第二個環，與「只多一條邊」矛盾。

## 解法比較

| 解法 | 時間 | 特點 |
|---|---|---|
| 併查集 | O(n·α) | 依序處理，天然符合「最後出現」 |
| DFS 找環 | O(n) | 能列出整個環；需額外處理「最後出現」 |

## 知識遷移

- **併查集偵測無向環**：[[0261]]、Kruskal（[[1584]]）。
- **有向版本**（LeetCode 685）：多出的邊可能造成「某節點有兩個父節點」或「有向環」，需要分情況討論，再結合併查集。
- **相關題目**：[[0323]]、[[0261]]、[[1584]]。

```python test
s = Solution()
assert s.findRedundantConnection([[1,2],[1,3],[2,3]]) == [2,3]
assert s.findRedundantConnection([[1,2],[2,3],[3,4],[1,4],[1,5]]) == [1,4]
assert s.findRedundantConnection([[3,4],[1,2],[2,4],[3,5],[2,5]]) == [2,5]
assert s.findRedundantConnection([[1,4],[3,4],[1,3],[1,2],[4,5]]) == [1,3]
random.seed(97)
for _ in range(100):
    n = random.randint(3, 10)
    tree = [[random.randint(1, i - 1), i] for i in range(2, n + 1)]
    existing = {tuple(sorted(e)) for e in tree}
    while True:
        a, b = random.sample(range(1, n + 1), 2)
        if tuple(sorted((a, b))) not in existing: break
    edges = tree + [[a, b]]; random.shuffle(edges)
    r = s.findRedundantConnection([e[:] for e in edges])
    rest = [e for e in edges if e != r]
    par = list(range(n + 1))
    def f(x):
        while par[x] != x: x = par[x]
        return x
    ok = True
    for x, y in rest:
        if f(x) == f(y): ok = False
        par[f(x)] = f(y)
    assert ok
    later = edges[edges.index(r) + 1:]
    for e in later:                                   # 之後的邊刪除都不行（否則答案應是更後面的）
        rest2 = [x for x in edges if x != e]; par = list(range(n + 1)); bad = False
        for x, y in rest2:
            if f(x) == f(y): bad = True
            par[f(x)] = f(y)
        assert bad
```
