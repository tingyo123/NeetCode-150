---
summary: 單字是節點、差一個字母的單字之間有邊，最短變換序列＝無權圖最短路徑＝BFS；用「萬用字元模式」（h*t）分組建邊，避免兩兩比較，雙向 BFS 進一步縮小搜尋量。
tags: [graph, BFS, shortest path, bidirectional BFS, implicit graph]
---

## 題目本質

從 `beginWord` 變換到 `endWord`，每次只能改**一個字母**，且每個中間單字都必須在 `wordList` 中。回傳最短變換序列的**單字數**（包含頭尾）；無法到達則回傳 0。

- `1 ≤ L = len(beginWord) ≤ 10`，`1 ≤ N = len(wordList) ≤ 5000`，所有單字等長、小寫、互異
- `beginWord` 不一定在 wordList 中；`endWord` 必須在 wordList 中才可能成功
- `hit → cog`，`wordList=["hot","dot","dog","lot","log","cog"] → 5`（hit→hot→dot→dog→cog）

## 解法探索

### 建模：隱式圖上的最短路徑

每個單字是節點，兩個單字只差一個字母就有一條無向邊。問題變成：**無權圖中從 beginWord 到 endWord 的最短路徑**——BFS 的標準應用（第一次到達即最短）。

### 如何快速找到鄰居

- **兩兩比較**：建圖需要 O(N² · L)，N = 5000 時約 2.5×10⁸，太慢。
- **逐位替換**：對單字的每個位置嘗試 26 個字母，檢查是否在字典集合中：每個單字 O(26 · L · L)（產生字串 + 雜湊各 O(L)）。
- **萬用字元模式分組**：`hot` 屬於模式 `*ot`、`h*t`、`ho*`。同一模式下的單字兩兩相鄰。預先建立 `模式 → 單字清單`，鄰居就是該單字所有模式下的其他單字。

> [!key]
> 模式分組把「兩兩比較」變成「依共同鍵分桶」——與 [[0049]] 用標準形分組是同一思想。

### 解法一：BFS + 模式分組（核心解法）

```python solution title="BFS + 萬用字元模式"
class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        if endWord not in wordList:
            return 0
        L = len(beginWord)
        buckets = defaultdict(list)
        for w in wordList:
            for i in range(L):
                buckets[w[:i] + "*" + w[i + 1:]].append(w)

        seen = {beginWord}
        q = deque([beginWord])
        steps = 1
        while q:
            for _ in range(len(q)):                         # 分層：每層多一次變換
                w = q.popleft()
                if w == endWord:
                    return steps
                for i in range(L):
                    key = w[:i] + "*" + w[i + 1:]
                    for nb in buckets[key]:
                        if nb not in seen:
                            seen.add(nb)
                            q.append(nb)
                    buckets[key] = []                       # 此模式的單字已全部入隊，清空避免重複掃描
            steps += 1
        return 0
```

**清空桶的優化**：一個模式桶中的單字在第一次被展開時就全部入隊了，之後再透過這個模式找鄰居只會得到已造訪的單字。清空後，每個桶只被完整掃描一次，總成本 O(N · L)（桶的總大小）× O(L)（建立模式字串）。

#### 複雜度

建桶 O(N · L²)，BFS O(N · L²)。空間 O(N · L²)（所有模式字串）。

### 解法二：雙向 BFS（核心解法：大幅減少搜尋量）

#### 思路推導

單向 BFS 的搜尋範圍隨深度呈指數成長（分支因子 b、深度 d 時約 bᵈ）。若從頭尾**同時**搜尋，各走 d/2 層就會相遇，搜尋量約 2·b^(d/2)。每次擴展**較小的那一側**，效果最好。

```python solution title="雙向 BFS"
class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        words = set(wordList)
        if endWord not in words:
            return 0
        front, back = {beginWord}, {endWord}
        words.discard(beginWord)
        words.discard(endWord)
        steps = 1
        letters = "abcdefghijklmnopqrstuvwxyz"
        while front and back:
            if len(front) > len(back):
                front, back = back, front                   # 永遠擴展較小的一側
            nxt = set()
            for w in front:
                for i in range(len(w)):
                    for ch in letters:
                        cand = w[:i] + ch + w[i + 1:]
                        if cand in back:
                            return steps + 1                # 兩側相遇
                        if cand in words:
                            words.remove(cand)              # 從字典移除 = 標記已造訪
                            nxt.add(cand)
            front = nxt
            steps += 1
        return 0
```

**為何在生成鄰居時檢查 `cand in back`**：front 的第 k 層與 back 的第 j 層相鄰時，路徑長度為 `steps + 1`（steps 是目前兩側已走過的單字數之和）。

## 解法比較

| 解法 | 找鄰居 | 搜尋範圍 | 特點 |
|---|---|---|---|
| 兩兩比較建圖 | O(N²L) 預處理 | 單向 | 過渡 |
| BFS + 模式桶 | O(L) 個桶 | 單向 | 預處理後鄰居查詢快 |
| 雙向 BFS + 逐位替換 | O(26L) 個候選 | 約為單向的平方根 | 深度大時優勢明顯 |

## 知識遷移

- **隱式圖**：節點與邊不是直接給出，而是由規則生成。開鎖（LeetCode 752）、最小基因變化（LeetCode 433）、[[0778]]、滑動謎題（LeetCode 773）。
- **雙向 BFS**：起點與終點都已知、分支因子大時使用。
- **列出所有最短路徑**（Word Ladder II，LeetCode 126）：BFS 時記錄每個節點的所有前驅（只來自上一層），再 DFS 回溯出路徑。
- **相關題目**：[[0994]]（分層 BFS）、[[0049]]（分組鍵）、[[0743]]（有權圖改用 Dijkstra）。

```python test
s = Solution()
assert s.ladderLength("hit", "cog", ["hot","dot","dog","lot","log","cog"]) == 5
assert s.ladderLength("hit", "cog", ["hot","dot","dog","lot","log"]) == 0
assert s.ladderLength("a", "c", ["a","b","c"]) == 2
assert s.ladderLength("hot", "dog", ["hot","dog"]) == 0
assert s.ladderLength("hot", "dog", ["hot","dog","dot"]) == 3
assert s.ladderLength("lost", "cost", ["most","fist","lost","cost","fish"]) == 2
assert s.ladderLength("red", "tax", ["ted","tex","red","tax","tad","den","rex","pee"]) == 4
```
