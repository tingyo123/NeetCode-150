---
summary: 每張機票恰好用一次＝在有向多重圖上找一條歐拉路徑；Hierholzer 演算法：依字典序走、走不動時把機場加入結果（後序），最後反轉——卡住的死路會自動被排到最後。
tags: [graph, Eulerian path, Hierholzer, DFS postorder]
---

## 題目本質

`tickets[i] = [from, to]` 是機票。從 `"JFK"` 出發，**每張機票恰好使用一次**，重建行程。若有多種合法行程，回傳**字典序最小**的。保證至少存在一種合法行程。

- `1 ≤ len(tickets) ≤ 300`，機場代碼為 3 個大寫字母
- `[["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]] → ["JFK","MUC","LHR","SFO","SJC"]`
- `[["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]] → ["JFK","ATL","JFK","SFO","ATL","SFO"]`

## 解法探索

### 這是歐拉路徑

機場是節點、機票是有向邊（可能重複），「每條邊恰好走一次」就是**歐拉路徑（Eulerian path）**。題目保證存在，問題是找字典序最小的那條。

### 貪婪地選字典序最小的鄰居，會出錯嗎？

會。例如 `JFK→KUL`、`JFK→NRT`、`NRT→JFK`：貪婪先走 `KUL`（字典序較小），但 KUL 沒有出邊，卡住了，還有兩張票沒用。正確答案是 `JFK→NRT→JFK→KUL`。

一種修補是**回溯**：走不通就退回，嘗試下一個鄰居。可行，但最壞情況是指數時間。

### Hierholzer 演算法：讓死路自動排到最後

> [!key]
> DFS：每次沿字典序最小的**未使用**邊前進（用過就刪除）。當一個節點**沒有剩餘出邊**時，把它加入結果串列（**後序**）。最後把結果反轉。

為什麼正確？一個節點只有在它的所有出邊都用完時才會被加入結果。若貪婪地先走進了死路（如 KUL），KUL 會**最先**被加入結果；回到 JFK 後繼續走 NRT → JFK，最後 JFK 才被加入。反轉後，死路 KUL 被排在最後——恰好是它應有的位置。每個「繞回來的子環」都會被正確地插入到主路徑中。

```diagram title="JFK→KUL, JFK→NRT, NRT→JFK"
DFS(JFK): 走 KUL → KUL 無出邊，post = [KUL]
          走 NRT → NRT 走 JFK → JFK 已無出邊，post = [KUL, JFK]
                 → NRT 無出邊，post = [KUL, JFK, NRT]
          JFK 無出邊，post = [KUL, JFK, NRT, JFK]
反轉：JFK → NRT → JFK → KUL
```

### 解法一：Hierholzer（核心解法）

鄰接串列按字典序**反向**排序，從尾端 `pop()` 就是取最小者，O(1)。

```python solution title="Hierholzer 歐拉路徑"
class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        graph = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            graph[a].append(b)                     # 反向排序：pop() 取得字典序最小
        route = []

        def visit(u):
            while graph[u]:
                visit(graph[u].pop())              # 使用並刪除這張機票
            route.append(u)                        # 後序：所有出邊用完才加入

        visit("JFK")
        return route[::-1]
```

**迭代版**（避免深遞迴）：堆疊頂端節點若還有出邊就推入下一站，否則彈出並加入結果。

```python solution title="Hierholzer 迭代版"
class Solution:
    def findItinerary(self, tickets: List[List[str]]) -> List[str]:
        graph = defaultdict(list)
        for a, b in sorted(tickets, reverse=True):
            graph[a].append(b)
        stack, route = ["JFK"], []
        while stack:
            if graph[stack[-1]]:
                stack.append(graph[stack[-1]].pop())
            else:
                route.append(stack.pop())
        return route[::-1]
```

#### 複雜度

排序 O(E log E)，DFS 每條邊一次 O(E)。空間 O(E)。

### 過渡解法：回溯

依字典序嘗試鄰居，用完所有機票即成功；失敗就把機票放回。第一個成功的路徑就是字典序最小者。最壞指數時間，但對比之下能清楚看出 Hierholzer 的價值：**不需要回溯，死路被後序自然地處理掉**。

## 知識遷移

- **歐拉路徑存在條件**（有向圖）：連通，且最多一個節點出度 − 入度 = 1（起點）、最多一個節點入度 − 出度 = 1（終點），其餘相等。無向圖：奇度數節點數為 0 或 2。
- 合法重新排列數對（LeetCode 2097）：同樣是 Hierholzer，但需要自己找起點。
- 破解保險箱（LeetCode 753）：De Bruijn 序列，在「n−1 位狀態」構成的圖上找歐拉迴路。
- **後序 + 反轉**：拓撲排序的 DFS 版（[[0210]]）也是後序反轉。

```python test
s = Solution()
assert s.findItinerary([["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]]) == ["JFK","MUC","LHR","SFO","SJC"]
assert s.findItinerary([["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]) == ["JFK","ATL","JFK","SFO","ATL","SFO"]
assert s.findItinerary([["JFK","KUL"],["JFK","NRT"],["NRT","JFK"]]) == ["JFK","NRT","JFK","KUL"]
assert s.findItinerary([["JFK","AAA"],["AAA","JFK"],["JFK","AAA"]]) == ["JFK","AAA","JFK","AAA"]
assert s.findItinerary([["EZE","AXA"],["TIA","ANU"],["ANU","JFK"],["JFK","ANU"],["ANU","EZE"],["TIA","ANU"],["AXA","TIA"],["TIA","JFK"],["ANU","TIA"],["JFK","TIA"]]) == ["JFK","ANU","EZE","AXA","TIA","ANU","JFK","TIA","ANU","TIA","JFK"]
```
