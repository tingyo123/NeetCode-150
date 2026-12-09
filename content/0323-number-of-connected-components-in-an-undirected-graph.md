---
summary: 連通分量數 = n − 成功合併的次數；併查集每次 union 兩個不同的組就讓分量數減一。DFS/BFS 則是每遇到未造訪節點計數一次並走訪整個分量。
tags: [graph, union find, DFS, connected components]
---

## 題目本質

`n` 個節點（0 到 n−1）與無向邊清單 `edges`，回傳連通分量的數量。

- `1 ≤ n ≤ 2000`，`1 ≤ len(edges) ≤ 5000`，無重邊
- `n=5, [[0,1],[1,2],[3,4]] → 2`；`n=5, [[0,1],[1,2],[2,3],[3,4]] → 1`
- LeetCode 323 為付費題，NeetCode 上可免費練習。

## 解法探索

### 兩種視角

1. **走訪視角**（與 [[0200]] 相同）：每遇到一個尚未造訪的節點，就是一個新分量；走訪並標記整個分量。
2. **合併視角**：一開始每個節點自成一組，共 n 組。每條邊把兩組合併——但若兩端早已同組，這條邊不改變組數。

> [!key]
> 分量數 = n − （真正合併了兩個不同組的邊數）。併查集讓「是否已同組」與「合併」都近乎 O(1)。

### 解法一：併查集（核心解法）

#### 兩個優化

- **路徑壓縮**：`find` 時讓路徑上的節點直接（或跳一層）指向根，之後查詢更快。
- **按秩（大小）合併**：把小樹掛到大樹下，避免樹變高。

兩者合用時，每次操作攤銷 O(α(n))，α 是反阿克曼函數，實務上 ≤ 4。

```python solution title="併查集（路徑壓縮 + 按大小合併）"
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        parent = list(range(n))
        size = [1] * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]   # 路徑減半
                x = parent[x]
            return x

        def union(a, b):
            ra, rb = find(a), find(b)
            if ra == rb:
                return False
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra                     # 小樹掛到大樹
            size[ra] += size[rb]
            return True

        return n - sum(union(a, b) for a, b in edges)
```

時間 O(n + E·α(n))，空間 O(n)。

### 解法二：DFS 計數（核心解法）

```python solution title="DFS"
class Solution:
    def countComponents(self, n: int, edges: List[List[int]]) -> int:
        graph = [[] for _ in range(n)]
        for a, b in edges:
            graph[a].append(b)
            graph[b].append(a)
        seen = [False] * n
        count = 0
        for i in range(n):
            if seen[i]:
                continue
            count += 1
            seen[i] = True
            stack = [i]
            while stack:
                u = stack.pop()
                for v in graph[u]:
                    if not seen[v]:
                        seen[v] = True
                        stack.append(v)
        return count
```

時間 O(n + E)，空間 O(n + E)。

## 解法比較

| 解法 | 時間 | 動態加邊 | 需要鄰接串列 |
|---|---|---|---|
| DFS / BFS | O(n + E) | 每次重算 | 是 |
| 併查集 | O(n + E·α) | 每條邊 O(α) | 否 |

**選擇依據**：邊是否陸續到來、是否需要隨時查詢連通性。併查集適合「只加邊、不刪邊」的動態連通性；需要路徑或距離資訊時則用 DFS/BFS。

## 知識遷移

**併查集模板**（本題的版本可直接重用）在以下題目中都會出現：

- [[0261]]：檢查樹（邊數 + 無環）。
- [[0684]]：第一條讓兩個已連通節點再次相連的邊。
- [[1584]]：Kruskal 最小生成樹。
- [[0128]]：數字與 ±1 合併的特化版本。
- 帳戶合併（LeetCode 721）、等式方程的可滿足性（LeetCode 990）、省份數量（LeetCode 547，鄰接矩陣版本的本題）。

```python test
s = Solution()
assert s.countComponents(5, [[0,1],[1,2],[3,4]]) == 2
assert s.countComponents(5, [[0,1],[1,2],[2,3],[3,4]]) == 1
assert s.countComponents(1, []) == 1
assert s.countComponents(4, [[2,3],[1,2],[1,3]]) == 2
assert s.countComponents(6, []) == 6
random.seed(89)
for _ in range(100):
    n = random.randint(1, 10)
    es = list({tuple(sorted(random.sample(range(n), 2))) for _ in range(random.randint(0, 12))} if n > 1 else set())
    par = list(range(n))
    def f(x):
        while par[x] != x: x = par[x]
        return x
    for a, b in es: par[f(a)] = f(b)
    assert s.countComponents(n, [list(e) for e in es]) == len({f(i) for i in range(n)})
```
