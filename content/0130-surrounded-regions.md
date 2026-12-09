---
summary: 判斷「被包圍」很難，判斷「沒被包圍」很容易——碰到邊界的 O 區域就是沒被包圍的；從邊界的 O 反向標記安全區，其餘的 O 全部翻成 X。
tags: [graph, grid, reverse search, DFS, BFS]
---

## 題目本質

`m × n` 網格由 `'X'` 與 `'O'` 組成。若一塊上下左右相連的 `'O'` 區域**完全被 `'X'` 包圍**（沒有任何格子在邊界上），就把整塊翻成 `'X'`。原地修改。

- `1 ≤ m, n ≤ 200`

```text title="範例"
X X X X         X X X X
X O O X    →    X X X X
X X O X         X X X X
X O X X         X O X X     ← 底邊的 O 碰到邊界，不被包圍
```

## 解法探索

### 正向判斷的困難

對每塊 O 區域走訪，若走訪過程中碰到邊界就不翻、否則翻。可行，但需要先走訪完整區域才知道結果，然後再走一次去翻轉（或記錄區域內所有格子）。

### 反過來定義

> [!key]
> 一塊 O 區域**不被包圍** ⇔ 它包含至少一個邊界上的 O ⇔ 它可以從某個邊界 O 走到。

所以：從所有邊界上的 O 出發走訪，把能到達的 O 標記為安全（例如暫時改成 `'S'`）。然後掃描整張網格：
- 仍是 `'O'` 的 → 被包圍，改成 `'X'`；
- 是 `'S'` 的 → 安全，改回 `'O'`。

這與 [[0417]] 相同：**從邊界反向搜尋**，避免對每個區域各自判斷。

### 解法一：邊界反向 DFS + 三態標記（核心解法）

```python solution title="邊界出發標記安全區"
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        m, n = len(board), len(board[0])
        stack = [(r, c) for r in range(m) for c in (0, n - 1) if board[r][c] == "O"]
        stack += [(r, c) for c in range(n) for r in (0, m - 1) if board[r][c] == "O"]
        while stack:
            r, c = stack.pop()
            if not (0 <= r < m and 0 <= c < n) or board[r][c] != "O":
                continue
            board[r][c] = "S"                        # 標記為安全
            stack.extend(((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))
        for r in range(m):
            for c in range(n):
                if board[r][c] == "O":
                    board[r][c] = "X"                # 被包圍
                elif board[r][c] == "S":
                    board[r][c] = "O"                # 還原安全區
```

這裡採用「彈出時檢查」的寫法：推入時不檢查、彈出時才判斷合法性。比「推入時檢查」多推入一些無效座標，但程式更短；兩者複雜度相同。

時間 O(m·n)，空間 O(m·n)。

### 解法二：併查集 + 虛擬邊界節點（補充解法）

建立一個虛擬節點 `dummy` 代表「邊界」。所有邊界上的 O 與 dummy 合併；所有相鄰的 O 互相合併。最後與 dummy 不在同一組的 O 就是被包圍的。

```python solution title="併查集 + 虛擬節點"
class Solution:
    def solve(self, board: List[List[str]]) -> None:
        m, n = len(board), len(board[0])
        parent = list(range(m * n + 1))
        dummy = m * n

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def union(a, b):
            parent[find(a)] = find(b)

        for r in range(m):
            for c in range(n):
                if board[r][c] != "O":
                    continue
                if r in (0, m - 1) or c in (0, n - 1):
                    union(r * n + c, dummy)
                for nr, nc in ((r + 1, c), (r, c + 1)):
                    if nr < m and nc < n and board[nr][nc] == "O":
                        union(r * n + c, nr * n + nc)
        root = find(dummy)
        for r in range(m):
            for c in range(n):
                if board[r][c] == "O" and find(r * n + c) != root:
                    board[r][c] = "X"
```

「虛擬節點」技巧把「是否碰到邊界」這個全域性質，轉成「是否與某個節點連通」的局部查詢。

## 知識遷移

- **反向定義 + 補集**：直接判斷 P 困難時，改為判斷 ¬P 並取補集。封閉島嶼數（LeetCode 1254）、飛地數量（LeetCode 1020）是同一題型。
- **虛擬節點**：把一類特殊位置（邊界、所有門、所有源點）合併成一個節點——多源 BFS（[[0286]]）的「超級源點」也是這個想法。
- **相關題目**：[[0417]]、[[0200]]、[[0684]]（併查集）。

```python test
s = Solution()
b = [list("XXXX"), list("XOOX"), list("XXOX"), list("XOXX")]
s.solve(b); assert ["".join(r) for r in b] == ["XXXX","XXXX","XXXX","XOXX"]
b = [["X"]]; s.solve(b); assert b == [["X"]]
b = [["O"]]; s.solve(b); assert b == [["O"]]
b = [list("OOO"), list("OOO"), list("OOO")]; s.solve(b); assert all(ch == "O" for r in b for ch in r)
b = [list("XOXOXO"), list("OXOXOX"), list("XOXOXO"), list("OXOXOX")]
s.solve(b); assert ["".join(r) for r in b] == ["XOXOXO","OXXXXX","XXXXXO","OXOXOX"]
```
