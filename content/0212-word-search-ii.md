---
summary: 對每個單字各做一次 Word Search 會重複探索相同前綴；把所有單字建成 Trie，網格 DFS 時同步在 Trie 上前進，前綴不存在就立刻剪枝，找到後移除葉節點避免重複搜尋。
tags: [trie, backtracking, DFS, grid, pruning]
---

## 題目本質

`m × n` 字母網格 `board` 與單字清單 `words`，找出所有能在網格中拼出的單字。單字由**上下左右相鄰**的格子依序組成，**同一格在同一個單字中不能重複使用**。

- `1 ≤ m, n ≤ 12`，`1 ≤ len(words) ≤ 3×10⁴`，每個單字長度 ≤ 10，單字互異
- 範例：`board=[["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]]`、`words=["oath","pea","eat","rain"] → ["eat","oath"]`

## 解法探索

### 直接重用 [[0079]]

對每個單字做一次網格 DFS 回溯。單次最壞 O(m·n·4·3^(L−1))，乘上 3×10⁴ 個單字，必然超時。

### 重複工作在哪裡

`oath`、`oat`、`oak` 的搜尋都會從每個 `o` 出發走 `o→a`——**共同前綴被反覆探索**。反過來看：與其「對每個單字搜網格」，不如「對網格的每條路徑，檢查它是否為某個單字的前綴」。

> [!key]
> 把所有單字建成 Trie。從每個格子出發 DFS，**同步**在 Trie 上前進一步：
> - 目前路徑不是任何單字的前綴（Trie 中沒有這個子節點）→ 立刻剪枝；
> - 到達 `is_end` 的節點 → 找到一個單字。
> 一次 DFS 同時搜尋所有單字。

### 三個關鍵優化

1. **節點直接存單字**（`node.word`）：找到時不必從路徑重建字串。
2. **找到後清除 `node.word`**：避免重複加入同一單字（題目要求不重複）。
3. **剪除無用的 Trie 葉節點**：某單字被找到後，若該節點沒有子節點，就從父節點刪除它。之後 DFS 走到這裡會更早剪枝。當 words 很多、很多單字已被找到時，這個優化影響很大。

### 解法一：Trie + 網格回溯 + 剪枝（核心解法）

```python solution title="Trie + DFS 回溯"
class TrieNode:
    __slots__ = ("children", "word")

    def __init__(self):
        self.children = {}
        self.word = None                      # 若此節點是某單字的結尾，存該單字


class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        root = TrieNode()
        for w in words:
            node = root
            for ch in w:
                node = node.children.setdefault(ch, TrieNode())
            node.word = w

        m, n = len(board), len(board[0])
        found = []

        def dfs(r, c, parent):
            ch = board[r][c]
            node = parent.children[ch]
            if node.word:
                found.append(node.word)
                node.word = None              # 避免重複
            board[r][c] = "#"                 # 標記已使用（回溯時還原）
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < m and 0 <= nc < n and board[nr][nc] in node.children:
                    dfs(nr, nc, node)
            board[r][c] = ch                  # 回溯
            if not node.children and not node.word:
                del parent.children[ch]       # 剪除已無用的葉節點

        for r in range(m):
            for c in range(n):
                if board[r][c] in root.children:
                    dfs(r, c, root)
        return found
```

**實作細節**
- 用 `"#"` 原地標記已使用的格子，省去 visited 集合；因為 `"#"` 不在任何 children 中，`board[nr][nc] in node.children` 這個檢查同時完成了「未使用」與「前綴存在」兩個判斷。
- 刪除葉節點要在回溯**之後**，並且只刪除自己（透過 parent）。

#### 複雜度

- 建 Trie：O(Σ 單字長度)。
- 搜尋：每個起點的 DFS 深度 ≤ 最長單字長度 L = 10，分支 ≤ 3（不回頭），最壞 O(m·n·4·3^(L−1))；但 Trie 剪枝讓實際探索量受「字典中存在的前綴」限制，遠小於最壞情況。
- 空間：Trie O(Σ 長度) + 遞迴 O(L)。

### 過渡解法：每個單字單獨搜尋

即對每個 word 呼叫 [[0079]]。正確但會超時。它的價值在於明確指出：**多模式搜尋時，要把模式合併成一個結構**。

## 知識遷移

- **多模式匹配 → 合併模式**：Trie 是最基本的合併；Aho-Corasick 自動機在 Trie 上加入失敗指標，能在文字中線性時間找出所有模式的出現位置。
- **同步走兩個結構**：網格 DFS + Trie 指標。類似地，[[0211]] 是在 Trie 上依模式 DFS。
- **回溯中的原地標記與還原**：[[0079]]、[[0051]]。
- **剪枝**：搜尋問題的效能幾乎都取決於剪得多早。這裡的剪枝條件「前綴不存在」來自資料結構，而不是數學性質。

```python test
s = Solution()
b = [["o","a","a","n"],["e","t","a","e"],["i","h","k","r"],["i","f","l","v"]]
assert sorted(s.findWords([r[:] for r in b], ["oath","pea","eat","rain"])) == ["eat","oath"]
assert s.findWords([["a","b"],["c","d"]], ["abcb"]) == []
assert sorted(s.findWords([["a","b"],["c","d"]], ["ab","cb","ad","bd","ac","ca","da","bc","db","adcb","dabc","abb","acb"])) == sorted(["ab","ac","bd","ca","db"])
assert sorted(s.findWords([["a"]], ["a", "aa"])) == ["a"]
assert sorted(s.findWords([["a","a"]], ["aaa"])) == []
assert sorted(s.findWords([["o","a","b","n"],["o","t","a","e"],["a","h","k","r"],["a","f","l","v"]], ["oa","oaa"])) == ["oa","oaa"]
```
