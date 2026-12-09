---
summary: 從每個房間找最近的門要做很多次 BFS；反過來把所有門同時當作起點做一次「多源 BFS」，每個房間第一次被觸及時的層數就是到最近門的距離。
tags: [graph, grid, multi-source BFS, shortest path]
---

## 題目本質

`m × n` 網格，每格是：`-1` 牆、`0` 門、`INF = 2147483647` 空房間。**原地**把每個空房間填入到最近門的步數（上下左右移動）；到不了任何門則維持 INF。

- `1 ≤ m, n ≤ 250`
- NeetCode 上的同名題為「Islands and Treasure」（門＝寶藏），邏輯相同。LeetCode 286 為付費題。

```text title="範例（INF 以 ∞ 表示）"
∞  -1  0  ∞          3  -1  0  1
∞   ∞  ∞ -1    →     2   2  1 -1
∞  -1  ∞ -1          1  -1  2 -1
0  -1  ∞  ∞          0  -1  3  4
```

## 解法探索

### 從房間出發：重複太多

對每個房間做一次 BFS 找最近的門：每次 O(mn)，共 O(mn) 個房間 → O((mn)²)，約 4×10⁹，太慢。

### 反過來：從門出發

「每個房間到**最近的**門」等價於「從**所有門同時**出發，每個房間第一次被到達的時間」。想像所有門同時放出水，水每單位時間擴散一格——每格被淹到的時間就是到最近門的距離。

> [!key]
> **多源 BFS**：把所有門一起放入初始佇列（距離 0），然後正常做 BFS。BFS 按距離遞增的順序處理節點，所以一個房間**第一次**被觸及時的距離，就是它到所有門的最短距離。

正確性與單源 BFS 相同：可以想像一個虛擬的超級起點，連到每個門，邊權為 0——多源 BFS 就是從超級起點出發的單源 BFS。

### 解法一：多源 BFS（核心解法）

網格中的 INF 本身就可作為「尚未造訪」的標記：只有值仍為 INF 的房間才會被更新與入隊。

```python solution title="多源 BFS O(mn)"
class Solution:
    def wallsAndGates(self, rooms: List[List[int]]) -> None:
        INF = 2147483647
        m, n = len(rooms), len(rooms[0])
        q = deque((r, c) for r in range(m) for c in range(n) if rooms[r][c] == 0)
        while q:
            r, c = q.popleft()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and rooms[nr][nc] == INF:
                    rooms[nr][nc] = rooms[r][c] + 1     # 第一次觸及即最短距離
                    q.append((nr, nc))
```

時間 O(m·n)：每格最多入隊一次。空間 O(m·n)（佇列）。

### 過渡解法：從每個門分別 BFS

對每個門各做一次 BFS，只在找到更短距離時更新。正確，但最壞情況 O(門數 × mn)。說明多源 BFS 的價值：**把 k 次搜尋合併成一次**。

### 補充：為什麼不能用 DFS

DFS 不按距離順序造訪節點，第一次到達某格時不一定是最短路徑；若改成「找到更短就更新並繼續」，最壞情況會反覆重訪，複雜度爆炸。**無權圖最短路徑 → BFS**。

## 知識遷移

- **多源 BFS 的辨識線索**：「每個點到**最近的**某類點的距離」、「多個起點同時擴散」。
- [[0994]]：所有腐爛橘子同時擴散，求全部腐爛所需時間（＝最大距離）。
- 01 矩陣（LeetCode 542）：每格到最近 0 的距離，與本題完全相同。
- 地圖中的最高點（LeetCode 1765）、離陸地最遠的水域（LeetCode 1162）。
- **反向思考**：[[0417]]、[[0130]] 也是從「目標」（海洋、邊界）往回走，而不是從每個格子出發。

```python test
s = Solution()
INF = 2147483647
g = [[INF,-1,0,INF],[INF,INF,INF,-1],[INF,-1,INF,-1],[0,-1,INF,INF]]
s.wallsAndGates(g)
assert g == [[3,-1,0,1],[2,2,1,-1],[1,-1,2,-1],[0,-1,3,4]]
g = [[-1]]; s.wallsAndGates(g); assert g == [[-1]]
g = [[INF]]; s.wallsAndGates(g); assert g == [[INF]]
g = [[0, INF, -1, INF]]; s.wallsAndGates(g); assert g == [[0, 1, -1, INF]]
```
