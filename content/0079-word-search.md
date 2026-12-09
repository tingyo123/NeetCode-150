---
summary: 從每個格子出發 DFS，第 k 步必須踩在 word[k] 上；走過的格子原地標記、回溯時還原，讓「同一格不能重用」的限制以 O(1) 檢查。
tags: [backtracking, DFS, grid, pruning]
---

## 題目本質

`m × n` 字母網格中，判斷 `word` 是否能由**上下左右相鄰**的格子依序拼出；**同一格不能重複使用**。

- `1 ≤ m, n ≤ 6`，`1 ≤ len(word) ≤ 15`，大小寫英文字母
- 範例網格 `[["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]]`：`"ABCCED" → True`、`"SEE" → True`、`"ABCB" → False`
- 進階：如何剪枝讓它在大網格上更快？

## 解法探索

### 為什麼需要回溯

路徑由「下一步往哪走」的一連串選擇構成，而且限制（不能重用格子）依賴於**整條路徑的歷史**。這是典型的搜尋問題：DFS 嘗試每個方向，走不通就退回上一步、恢復狀態、試下一個方向。

### 狀態與剪枝

- 狀態：目前位置 `(r, c)`、已匹配長度 `k`、哪些格子已在路徑上。
- 立即失敗：越界、`board[r][c] != word[k]`、格子已在路徑上。
- 成功：`k == len(word)`。

> [!key]
> 「已在路徑上」用原地標記實現：進入格子時把它改成 `'#'`，回溯時改回原字元。因為 `'#'` 不等於任何字母，`board[r][c] != word[k]` 這個檢查同時處理了重用問題。

### 解法一：DFS 回溯 + 原地標記（核心解法）

```python solution title="DFS 回溯"
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        m, n = len(board), len(board[0])

        def dfs(r, c, k):
            if k == len(word):
                return True
            if not (0 <= r < m and 0 <= c < n) or board[r][c] != word[k]:
                return False
            board[r][c] = "#"                         # 標記在路徑上
            found = (dfs(r + 1, c, k + 1) or dfs(r - 1, c, k + 1) or
                     dfs(r, c + 1, k + 1) or dfs(r, c - 1, k + 1))
            board[r][c] = word[k]                     # 回溯：還原
            return found

        return any(dfs(r, c, 0) for r in range(m) for c in range(n))
```

**即使找到也要還原**：`found` 為 True 時仍先還原再回傳，保持輸入不被破壞（也讓函式可重複呼叫）。

#### 複雜度

從每個格子出發；第一步 4 個方向，之後每步最多 3 個（不回頭）。時間 O(m·n·4·3^(L−1))，L = len(word)。空間 O(L)（遞迴深度）。

### 進階剪枝（實務上很有效）

1. **字元計數預檢**：若 word 中某字元的數量多於網格中的數量，直接回傳 False。
2. **反轉字串**：若 word 首字元在網格中出現次數多於尾字元，把 word 反轉後再搜——起點更少，搜尋樹在一開始就更窄。

```python solution title="DFS + 計數預檢 + 反轉剪枝"
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        m, n = len(board), len(board[0])
        cnt = Counter(ch for row in board for ch in row)
        if any(cnt[ch] < k for ch, k in Counter(word).items()):
            return False
        if cnt[word[0]] > cnt[word[-1]]:
            word = word[::-1]                         # 從較稀有的一端開始

        def dfs(r, c, k):
            if board[r][c] != word[k]:
                return False
            if k == len(word) - 1:
                return True
            board[r][c] = "#"
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < m and 0 <= nc < n and dfs(nr, nc, k + 1):
                    board[r][c] = word[k]
                    return True
            board[r][c] = word[k]
            return False

        return any(dfs(r, c, 0) for r in range(m) for c in range(n))
```

## 解法比較

| 解法 | 最壞複雜度 | 實際表現 |
|---|---|---|
| 基本回溯 | O(mn·3^L) | 小網格足夠 |
| + 計數預檢 + 反轉 | 同上 | 對刻意構造的困難輸入（如滿網格 A、word = AAA…AB）大幅加速 |

## 知識遷移

- **網格 DFS 回溯模板**：四方向、邊界檢查、原地標記與還原。[[0200]] 也是網格 DFS，但**不還原**——因為島嶼問題只需造訪每格一次，而這裡同一格可以出現在不同路徑中。這是「搜尋路徑」與「走訪連通區域」的根本差異。
- [[0212]]：多個單字同時搜尋，用 Trie 合併前綴。
- [[0051]]：回溯中的約束檢查與狀態還原。
- [[0329]]：網格上的最長遞增路徑——因為遞增約束天然避免重訪，可以記憶化而不需回溯。

```python test
s = Solution()
B = lambda: [["A","B","C","E"],["S","F","C","S"],["A","D","E","E"]]
assert s.exist(B(), "ABCCED") is True
assert s.exist(B(), "SEE") is True
assert s.exist(B(), "ABCB") is False
assert s.exist([["a"]], "a") is True
assert s.exist([["a","b"],["c","d"]], "abdc") is True
assert s.exist([["a","b"],["c","d"]], "abcd") is False
b = B(); s.exist(b, "ABCCED"); assert b == B()
assert s.exist([["A"]*4 for _ in range(4)], "A"*9 + "B") is False
```
