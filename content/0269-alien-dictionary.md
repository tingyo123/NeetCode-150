---
summary: 已排序字典中，相鄰兩字的第一個不同字母給出一條「前者 < 後者」的邊；所有字母構成有向圖，拓撲排序即字母順序。要處理「前綴排在後面」的非法情況與環。
tags: [graph, topological sort, string, Kahn]
---

## 題目本質

外星語言使用小寫英文字母，但字母順序未知。給定一份**依外星字典序排好**的單字清單 `words`，推導出字母的順序（任一合法順序），只需包含出現過的字母。若清單本身不可能是合法排序，回傳 `""`。

- `1 ≤ len(words) ≤ 100`，每個單字長度 ≤ 100
- `["wrt","wrf","er","ett","rftt"] → "wertf"`
- `["z","x","z"] → ""`（z < x 且 x < z，矛盾）
- `["abc","ab"] → ""`（較長的字排在其前綴之前，不合法）
- LeetCode 269 為付費題，NeetCode 上可免費練習。

## 解法探索

### 從排序中萃取資訊

字典序的定義：比較兩個字時，找到**第一個不同的位置**，該位置字母較小者排前面；若一個字是另一個的前綴，較短者排前面。

所以由相鄰兩個單字 `w1 < w2`（已排序）可以得到：

- 找到第一個不同的位置 j：得到 `w1[j] < w2[j]`——一條有向邊 `w1[j] → w2[j]`。之後的字母**不提供任何資訊**。
- 若沒有不同的位置，且 `len(w1) > len(w2)`（w2 是 w1 的前綴卻排在後面）：**矛盾**，直接回傳 `""`。

只需要比較**相鄰**的單字對：非相鄰的關係可由傳遞性推出。

> [!key]
> 字母是節點、萃取出的關係是邊；字母順序 = 這張有向圖的**拓撲排序**（[[0210]]）。有環 ⇒ 矛盾 ⇒ `""`。

### 解法一：萃取邊 + Kahn 拓撲排序（核心解法）

```python solution title="建圖 + Kahn"
class Solution:
    def alienOrder(self, words: List[str]) -> str:
        graph = {ch: set() for w in words for ch in w}   # 所有出現過的字母都要是節點
        indeg = {ch: 0 for ch in graph}
        for w1, w2 in zip(words, words[1:]):
            for a, b in zip(w1, w2):
                if a != b:
                    if b not in graph[a]:                 # 避免重複邊造成入度重複計算
                        graph[a].add(b)
                        indeg[b] += 1
                    break                                 # 只有第一個不同的字母有意義
            else:
                if len(w1) > len(w2):                     # 前綴排在後面：不合法
                    return ""
        q = deque(ch for ch in graph if indeg[ch] == 0)
        order = []
        while q:
            u = q.popleft()
            order.append(u)
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return "".join(order) if len(order) == len(graph) else ""   # 有環則無法排完
```

**三個容易漏掉的細節**
1. 只出現過、但沒有任何邊的字母也要輸出——初始化時把所有字母都放進圖。
2. 同一條邊可能被多對單字產生，用集合去重，否則入度會多算，導致該字母永遠無法入隊。
3. `for … else`：只有在迴圈**沒有 break**（找不到不同字母）時才檢查前綴情況。

#### 複雜度

設 C 為所有單字的總字元數。萃取邊 O(C)；字母最多 26 個、邊最多 26² 個，拓撲排序 O(26 + 26²)。總計 O(C)。

### 解法二：DFS 後序拓撲排序（補充解法）

建圖方式相同，用 [[0210]] 的 DFS 三色 + 後序反轉，遇到灰色節點即有環。

```python solution title="建圖 + DFS 後序"
class Solution:
    def alienOrder(self, words: List[str]) -> str:
        graph = {ch: set() for w in words for ch in w}
        for w1, w2 in zip(words, words[1:]):
            for a, b in zip(w1, w2):
                if a != b:
                    graph[a].add(b)
                    break
            else:
                if len(w1) > len(w2):
                    return ""
        state, post = {}, []                              # 無鍵＝白、1＝灰、2＝黑

        def dfs(u):
            state[u] = 1
            for v in graph[u]:
                if state.get(v) == 1:
                    return False
                if v not in state and not dfs(v):
                    return False
            state[u] = 2
            post.append(u)
            return True

        for ch in graph:
            if ch not in state and not dfs(ch):
                return ""
        return "".join(reversed(post))
```

## 知識遷移

- **從資料中萃取約束、再求解**：這類題目分兩步——建模（什麼是節點、什麼是邊、哪些資訊無效）與求解（拓撲排序）。建模出錯是主要的失分點。
- **驗證外星字典**（LeetCode 953）：已知順序，檢查清單是否已排序——本題的反向問題。
- **序列重建**（LeetCode 444）：判斷拓撲排序是否唯一（Kahn 過程中佇列大小始終為 1）。
- **相關題目**：[[0207]]、[[0210]]、[[0242]]（字母頻率）。

```python setup
def check(words, order):
    if order == "": return False
    rank = {c: i for i, c in enumerate(order)}
    if set(rank) != {c for w in words for c in w}: return False
    key = lambda w: [rank[c] for c in w]
    return all(key(a) <= key(b) for a, b in zip(words, words[1:]))
```

```python test
s = Solution()
assert s.alienOrder(["wrt","wrf","er","ett","rftt"]) == "wertf"
assert s.alienOrder(["z","x"]) == "zx"
assert s.alienOrder(["z","x","z"]) == ""
assert s.alienOrder(["abc","ab"]) == ""
assert sorted(s.alienOrder(["z","z"])) == ["z"]
assert check(["ab","adc"], s.alienOrder(["ab","adc"]))
assert check(["ac","ab","zc","zb"], s.alienOrder(["ac","ab","zc","zb"]))
assert s.alienOrder(["a","b","a"]) == ""
r = s.alienOrder(["wrt","wrtkj"]); assert sorted(r) == sorted("wrtkj")
```
