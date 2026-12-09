---
summary: 一個括號字串有效 ⇔ 任何前綴中右括號都不多於左括號、且總數各為 n；回溯時只在「左括號還有剩」時放左、「右括號少於左括號」時放右，每條路徑都必然有效。
tags: [backtracking, parentheses, pruning, Catalan]
---

## 題目本質

給定 `n` 對括號，生成所有**有效**的括號組合。

- `1 ≤ n ≤ 8`
- `n=3 → ["((()))","(()())","(())()","()(())","()()()"]`

## 解法探索

### 先生成全部再過濾？

長度 2n 的字串每位兩種，共 2²ⁿ 個；n = 8 時 65536 個，各用 [[0020]] 的方法檢查。可行，但絕大多數都是無效字串。更好的做法是**只生成有效的**。

### 有效性的前綴條件

只有一種括號時，有效等價於：

1. 左右括號各恰好 n 個；
2. 任何前綴中，`)` 的數量 ≤ `(` 的數量（否則某個 `)` 找不到配對）。

> [!key]
> 逐字元建構時，維護 `open`、`close` 的數量：
> - 可以加 `(` ⇔ `open < n`；
> - 可以加 `)` ⇔ `close < open`。
> 只要遵守這兩條，任何長度 2n 的結果都必然有效——**剪枝條件直接就是有效性的定義**，不會走進任何死路。

### 解法一：回溯（核心解法）

```python solution title="計數約束回溯"
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        res, path = [], []

        def dfs(open_, close):
            if len(path) == 2 * n:
                res.append("".join(path))
                return
            if open_ < n:
                path.append("(")
                dfs(open_ + 1, close)
                path.pop()
            if close < open_:
                path.append(")")
                dfs(open_, close + 1)
                path.pop()

        dfs(0, 0)
        return res
```

#### 複雜度

答案數是第 n 個卡特蘭數 `Cₙ = C(2n, n)/(n+1)`，漸近約 `4ⁿ / (n^1.5 √π)`。因為不會走進死路，搜尋樹的節點數與輸出量同階，時間 O(Cₙ · n)（每個答案建構字串 O(n)）。空間 O(n)。

### 解法二：依「第一個 `(` 的配對位置」分解（補充解法）

任何非空有效字串都可唯一寫成 `"(" + A + ")" + B`，其中 A、B 都是有效字串（A 是被第一個左括號包住的部分）。若 A 有 k 對，B 就有 n−1−k 對：

```python solution title="遞迴分解 + 記憶化"
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        @lru_cache(maxsize=None)
        def gen(m):
            if m == 0:
                return ("",)
            return tuple("(" + a + ")" + b
                         for k in range(m)
                         for a in gen(k)
                         for b in gen(m - 1 - k))
        return list(gen(n))
```

這個分解正是卡特蘭數遞推式 `Cₙ = Σ Cₖ·Cₙ₋₁₋ₖ` 的由來，也揭示了括號序列與二元樹（A 為左子樹、B 為右子樹）的一一對應。

## 解法比較

| 解法 | 生成方式 | 特點 |
|---|---|---|
| 全部生成 + 過濾 | 2²ⁿ 個候選 | 浪費 |
| 計數約束回溯 | 只走合法路徑 | 標準解、無死路 |
| 結構分解 | 遞推組合 | 揭示卡特蘭結構，可記憶化 |

## 知識遷移

- **把有效性條件轉成「前綴約束」**，用作回溯剪枝：路徑上每一步都保持「仍有可能完成」，就不會浪費搜尋。
- **卡特蘭數家族**：n 個節點的二元樹形狀數（LeetCode 96）、出入堆疊序列數、凸多邊形三角剖分數都是 Cₙ。
- [[0020]]：判斷有效性（多種括號需要堆疊）。
- [[0678]]：含 `*` 的有效性判斷——同樣是前綴的「未閉合數」，但變成一個範圍。
- 刪除無效括號（LeetCode 301）：BFS/回溯 + 同樣的計數條件。

```python test
s = Solution()
assert sorted(s.generateParenthesis(3)) == sorted(["((()))","(()())","(())()","()(())","()()()"])
assert s.generateParenthesis(1) == ["()"]
cat = [1, 1, 2, 5, 14, 42, 132, 429, 1430]
for n in range(1, 9):
    r = s.generateParenthesis(n)
    assert len(r) == cat[n] == len(set(r))
    for t in r:
        bal = 0
        for ch in t:
            bal += 1 if ch == "(" else -1
            assert bal >= 0
        assert bal == 0
```
