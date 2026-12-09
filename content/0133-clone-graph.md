---
summary: 圖可能有環，複製時必須記住「哪個舊節點已經有複本」；雜湊表 old→new 同時充當 visited 集合，DFS/BFS 走訪時為每條邊連到對應的新節點。
tags: [graph, DFS, BFS, hash map, deep copy]
---

## 題目本質

給定**連通無向圖**中某個節點的參考，回傳整張圖的**深拷貝**。節點定義：

```python title="節點定義（LeetCode 提供）"
class Node:
    def __init__(self, val = 0, neighbors = None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []
```

- 節點數 `0 ≤ n ≤ 100`，`val` 為 1..n 且唯一；無重邊、無自環
- 測資以鄰接串列表示：`[[2,4],[1,3],[2,4],[1,3]]`（節點 1 的鄰居為 2、4，依此類推）

## 解法探索

### 樹的複製 vs. 圖的複製

複製樹時只需遞迴：`copy(node) = Node(val, copy(left), copy(right))`。圖有兩個新問題：

1. **環**：1 → 2 → 1，天真的遞迴會無限循環。
2. **共享**：多個節點指向同一個鄰居，必須指向**同一個**複本，而不是各自複製一份。

兩者都由同一個工具解決：

> [!key]
> 維護 `old_to_new`：舊節點 → 已建立的新節點。遇到已在表中的節點，直接回傳其複本（解決環與共享）；否則建立新節點、**先登記到表中**，再處理鄰居。

「先登記再處理鄰居」很關鍵：若處理完鄰居才登記，遇到環時鄰居會回頭複製自己，造成無限遞迴。

這與 [[0138]]（帶 random 指標的串列複製）完全是同一模式。

### 解法一：DFS + 雜湊表（核心解法）

```python solution title="遞迴 DFS"
class Solution:
    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:
        old_to_new = {}

        def clone(cur):
            if cur in old_to_new:
                return old_to_new[cur]
            copy = Node(cur.val)
            old_to_new[cur] = copy                    # 先登記，再處理鄰居
            copy.neighbors = [clone(nb) for nb in cur.neighbors]
            return copy

        return clone(node) if node else None
```

時間 O(V + E)，空間 O(V)（雜湊表 + 遞迴深度）。

### 解法二：BFS + 雜湊表（補充解法）

先建立起點的複本；從佇列取出舊節點時，為每個鄰居（若尚未複製則建立並入隊）在新節點的 neighbors 中加入對應複本。

```python solution title="BFS"
class Solution:
    def cloneGraph(self, node: Optional['Node']) -> Optional['Node']:
        if not node:
            return None
        old_to_new = {node: Node(node.val)}
        q = deque([node])
        while q:
            cur = q.popleft()
            for nb in cur.neighbors:
                if nb not in old_to_new:
                    old_to_new[nb] = Node(nb.val)
                    q.append(nb)
                old_to_new[cur].neighbors.append(old_to_new[nb])
        return old_to_new[node]
```

每條無向邊在兩端各被處理一次，正好建立新圖中對應的兩個方向。不受遞迴深度限制。

## 知識遷移

- **深拷貝的通用模式**：先建立並登記複本，再處理引用。[[0138]]、Python 的 `copy.deepcopy(memo=...)`。
- **雜湊表兼任 visited**：在圖走訪中，若每個節點本來就需要關聯某個資料（複本、距離、父節點），這個表本身就能判斷是否造訪過。
- **相關題目**：[[0138]]、[[0200]]（圖走訪）、[[0207]]（有向圖）。

```python setup
class Node:
    def __init__(self, val = 0, neighbors = None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

def build_graph(adj):
    if not adj: return None
    nodes = [Node(i + 1) for i in range(len(adj))]
    for i, nbs in enumerate(adj):
        nodes[i].neighbors = [nodes[j - 1] for j in nbs]
    return nodes[0]

def dump_graph(start):
    if not start: return [], set()
    seen, q = {start}, deque([start])
    while q:
        u = q.popleft()
        for v in u.neighbors:
            if v not in seen: seen.add(v); q.append(v)
    by_val = sorted(seen, key=lambda x: x.val)
    return [[v.val for v in u.neighbors] for u in by_val], {id(x) for x in seen}
```

```python test
s = Solution()
for adj in ([[2,4],[1,3],[2,4],[1,3]], [[]], [], [[2],[1]], [[2,3],[1,3],[1,2]]):
    g = build_graph(adj)
    c = s.cloneGraph(g)
    got, ids_new = dump_graph(c)
    _, ids_old = dump_graph(g)
    assert got == adj, (adj, got)
    assert not (ids_new & ids_old)
```
