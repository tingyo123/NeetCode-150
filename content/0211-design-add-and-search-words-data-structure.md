---
summary: 一般字元在 Trie 上只有一條路可走，`.` 則要嘗試所有子節點——search 變成在 Trie 上的 DFS，只在遇到 `.` 時分岔。
tags: [trie, DFS, wildcard, design]
---

## 題目本質

設計 `WordDictionary`：

- `addWord(word)`：加入單字。
- `search(word)`：是否存在已加入的單字與 `word` 匹配；`word` 可含 `.`，**匹配任意一個字母**。

限制：`addWord` 的單字只含小寫字母；`search` 的單字最多含 **2 個** `.`；長度 ≤ 25；呼叫次數 ≤ 10⁴。

範例：`addWord("bad"), addWord("dad"), addWord("mad")`；`search("pad")→False`；`search("bad")→True`；`search(".ad")→True`；`search("b..")→True`

## 解法探索

### 雜湊集合 + 萬用字元？

沒有 `.` 時，`set` 即可。有 `.` 時：
- 枚舉 `.` 的所有替換：每個 `.` 有 26 種，2 個就是 676 個候選，每個 O(L) 查詢——可行但浪費，且限制一放寬就爆炸。
- 依長度分組，逐一比對同長度的單字：最壞 O(N·L)。

### Trie：把萬用字元變成「分岔」

在 [[0208]] 的 Trie 上，一般字元只有一個子節點可走；`.` 代表「任一子節點都可以」，於是 search 成為 DFS：

> [!key]
> `dfs(node, i)`：從 node 出發能否匹配 `word[i:]`。
> - `i == len(word)`：回傳 `node.is_end`。
> - `word[i]` 是字母：只走該字母的子節點。
> - `word[i] == '.'`：對每個子節點嘗試 `dfs(child, i+1)`，任一成功即成功。

Trie 的優勢在於**共同前綴只走一次**，並且不存在的分支會立即剪掉。

### 解法一：Trie + DFS（核心解法）

```python solution title="Trie + DFS"
class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end = False


class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def addWord(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end = True

    def search(self, word: str) -> bool:
        def dfs(node, i):
            for j in range(i, len(word)):       # 連續的一般字元用迴圈走，減少遞迴
                ch = word[j]
                if ch == ".":
                    return any(dfs(child, j + 1) for child in node.children.values())
                node = node.children.get(ch)
                if node is None:
                    return False
            return node.is_end

        return dfs(self.root, 0)
```

`any(...)` 搭配產生器會在第一個成功時短路。

#### 複雜度

- `addWord`：O(L)。
- `search`：無 `.` 時 O(L)；每個 `.` 最多分岔 26 路，最多 2 個 `.` → O(26² · L)。一般情況下，若 `.` 數量不受限，最壞是走遍整棵 Trie，O(Trie 節點數)。
- 空間：O(總字元數)。

### 補充：依長度分組 + 逐字比對

`by_len[L]` 存所有長度為 L 的單字，search 時逐一比對（`.` 跳過）。實作極簡，在單字數少時足夠；但無法利用共同前綴剪枝，大字典時明顯慢於 Trie。它是評估 Trie 價值的好基準。

```python solution title="依長度分組（基準解法）"
class WordDictionary:
    def __init__(self):
        self.by_len = defaultdict(set)

    def addWord(self, word: str) -> None:
        self.by_len[len(word)].add(word)

    def search(self, word: str) -> bool:
        if "." not in word:
            return word in self.by_len[len(word)]
        return any(all(p == "." or p == c for p, c in zip(word, w))
                   for w in self.by_len[len(word)])
```

## 解法比較

| 設計 | search（含 `.`） | 特點 |
|---|---|---|
| 依長度分組 | O(同長度單字數 · L) | 簡單，大字典慢 |
| Trie + DFS | O(26^k · L)，k 為 `.` 數 | 共用前綴、提早剪枝 |

## 知識遷移

- **萬用字元 = 搜尋樹的分岔**：正規表示式 `.` 與 `*` 匹配（[[0010]]）是同一想法的進階版，`*` 讓分岔數不固定，需要 DP 記憶化。
- **在 Trie 上做 DFS**：[[0212]] 在網格與 Trie 上同步 DFS。
- **相關題目**：[[0208]]（Trie 基礎）、[[0079]]（DFS 回溯）。

```python test
wd = WordDictionary()
for w in ("bad", "dad", "mad"):
    wd.addWord(w)
assert wd.search("pad") is False
assert wd.search("bad") is True
assert wd.search(".ad") is True
assert wd.search("b..") is True
assert wd.search("...") is True
assert wd.search("....") is False
assert wd.search("..") is False
wd.addWord("a")
assert wd.search(".") is True and wd.search("a.") is False
```
