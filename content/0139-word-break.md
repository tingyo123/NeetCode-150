---
summary: s[:i] 可拆分 ⇔ 存在 j 使 s[:j] 可拆分且 s[j:i] 是字典中的單字；dp 只記錄「可不可以」，避免回溯中大量重複的後綴判斷。只需嘗試長度不超過最長單字的 s[j:i]。
tags: [dynamic programming, string segmentation, memoization, trie]
---

## 題目本質

判斷字串 `s` 能否被切分成一個或多個字典 `wordDict` 中的單字（可重複使用）。

- `1 ≤ len(s) ≤ 300`，`1 ≤ len(wordDict) ≤ 1000`，單字長度 ≤ 20，單字互異
- `"leetcode", ["leet","code"] → True`；`"applepenapple", ["apple","pen"] → True`；`"catsandog", ["cats","dog","sand","and","cat"] → False`

## 解法探索

### 回溯的問題

從頭嘗試每個能匹配的前綴單字，再遞迴處理剩下的後綴。最壞情況下（如 `s = "aaaa…ab"`、字典 `["a","aa","aaa",…]`）有指數多種切法，而且**同一個後綴會被反覆判斷**——無論前面怎麼切，只要都切到位置 j，「`s[j:]` 能否拆分」的答案都一樣。

> [!key]
> 狀態只需要「目前切到哪個位置」。`dp[i]` = `s[:i]` 能否被完整拆分。
> `dp[i] = any(dp[j] and s[j:i] in words for j < i)`，`dp[0] = True`。

這是「切割字串型 DP」：最後一段是某個單字 `s[j:i]`，其餘部分 `s[:j]` 必須可拆分。與 [[0091]] 相同的結構，只是「最後一段」的合法條件從「1–26」變成「在字典中」。

### 解法一：自底向上 DP（核心解法）

只需嘗試長度 ≤ 最長單字長度 L 的最後一段，把內層迴圈從 O(n) 降到 O(L)。

```python solution title="DP O(n·L²)"
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)
        max_len = max(map(len, words))
        n = len(s)
        dp = [True] + [False] * n
        for i in range(1, n + 1):
            for j in range(max(0, i - max_len), i):
                if dp[j] and s[j:i] in words:
                    dp[i] = True
                    break                            # 找到一種即可
        return dp[n]
```

時間 O(n · L · L)：n 個位置 × L 個候選起點 × O(L) 的切片與雜湊。空間 O(n)。

### 解法二：以字典單字為轉移（補充解法）

反過來，對每個可拆分的位置 i，嘗試接上每個單字 w：若 `s.startswith(w, i)`，則 `dp[i + len(w)] = True`。當字典很小時更快。

```python solution title="向前推送"
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        n = len(s)
        dp = [True] + [False] * n
        for i in range(n):
            if not dp[i]:
                continue
            for w in wordDict:
                if s.startswith(w, i):
                    dp[i + len(w)] = True
        return dp[n]
```

時間 O(n · |dict| · L)。「拉取」（pull：dp[i] 從之前的狀態求得）與「推送」（push：dp[i] 去更新之後的狀態）是 DP 的兩種寫法，結果相同。

### 解法三：記憶化 DFS（過渡 → 核心的橋樑）

在回溯上加上 `lru_cache(start)`，就把指數時間降到多項式——這是理解「回溯 + 記憶化 = DP」的最佳例子。

```python solution title="記憶化 DFS"
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)

        @lru_cache(maxsize=None)
        def can(start):
            if start == len(s):
                return True
            return any(s[start:end] in words and can(end)
                       for end in range(start + 1, len(s) + 1))
        return can(0)
```

### 補充：Trie 加速

把字典建成 Trie（[[0208]]），從每個可達的位置 i 沿著 s 在 Trie 上走，走到 `is_end` 的節點就把對應位置設為可達。避免了反覆的切片與雜湊，每個位置 O(L)。

```python solution title="Trie + 可達位置"
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        trie = {}
        for w in wordDict:                    # 建 Trie：巢狀字典，"$" 表示單字結尾
            node = trie
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = True
        n = len(s)
        ok = [True] + [False] * n             # ok[i]：s[:i] 能被切分
        for i in range(n):
            if not ok[i]:
                continue
            node = trie
            for j in range(i, n):             # 從 i 沿著 s 在 Trie 上往下走
                node = node.get(s[j])
                if node is None:              # 沒有單字以 s[i..j] 為前綴：停止
                    break
                if "$" in node:               # s[i..j] 是單字：j+1 可達
                    ok[j + 1] = True
        return ok[n]
```

## 解法比較

| 解法 | 時間 | 備註 |
|---|---|---|
| 純回溯 | 指數 | 重疊子問題 |
| 記憶化 DFS | O(n²·L) | 自頂向下 |
| DP（限長度） | O(n·L²) | 標準解 |
| DP + Trie | O(n·L) | 字典大時最快 |

## 知識遷移

- **回溯 → 記憶化 → DP**：當回溯的「未來」只取決於一個小狀態（這裡是 start 位置），就可以記憶化。
- **列出所有拆分方式**（LeetCode 140）：答案本身可能是指數級，需要回溯；但可以先用本題的 DP 剪掉「不可能完成」的分支。
- **相關題目**：[[0091]]（切割 + 條件轉移）、[[0131]]（切割 + 回文 + 列舉）、[[0208]]、[[0322]]（「最後一個物品」的 DP 結構）。

```python test
s = Solution()
assert s.wordBreak("leetcode", ["leet","code"]) is True
assert s.wordBreak("applepenapple", ["apple","pen"]) is True
assert s.wordBreak("catsandog", ["cats","dog","sand","and","cat"]) is False
assert s.wordBreak("a", ["b"]) is False
assert s.wordBreak("aaaaaaa", ["aaaa","aaa"]) is True
assert s.wordBreak("a" * 150 + "b", ["a","aa","aaa","aaaa","aaaaa"]) is False
assert s.wordBreak("cars", ["car","ca","rs"]) is True
```
