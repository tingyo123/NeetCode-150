---
summary: 共用前綴的字串共用路徑：每條邊代表一個字元，節點上的 is_end 標記區分「完整單字」與「只是前綴」；所有操作都是 O(字串長度)，與字典大小無關。
tags: [trie, prefix tree, design]
---

## 題目本質

實作字典樹（Trie）：

- `insert(word)`：插入單字。
- `search(word)`：單字是否**曾被插入**（完整匹配）。
- `startsWith(prefix)`：是否有任何已插入單字以 `prefix` 開頭。

限制：只含小寫字母；長度 ≤ 2000；總呼叫次數 ≤ 3×10⁴。

範例：`insert("apple"); search("apple")→True; search("app")→False; startsWith("app")→True; insert("app"); search("app")→True`

## 解法探索

### 雜湊集合能做什麼、不能做什麼

`set` 可以 O(L) 完成 `insert` 與 `search`（L 為長度，雜湊需要讀整個字串）。但 `startsWith` 需要檢查所有單字的前綴，O(N·L)。若預先把所有前綴都放進另一個集合，空間會膨脹到 O(N·L²)（每個單字的每個前綴都要存一份字串）。

### 讓共同前綴共用儲存

`apple`、`app`、`apply` 共用前綴 `app`。把字串看成從根出發的一條路徑，**每一步選擇一個字元**：

```diagram title="插入 app、apple、apply、bat 後的 Trie（* 表示 is_end）"
(root)
 ├─ a ─ p ─ p* ─ l ─┬─ e*
 │                  └─ y*
 └─ b ─ a ─ t*
```

- 前綴查詢 = 沿路徑走 `len(prefix)` 步，走得完就存在。
- 完整單字需要額外標記 `is_end`：`app` 的路徑存在，不代表 `app` 被插入過（例如只插入 `apple` 時）。

> [!key]
> 節點 = 「某個前綴」；邊 = 「再接一個字元」；`is_end` = 「這個前綴本身是一個完整單字」。

### 解法一：字典子節點（核心解法）

```python solution title="dict 子節點"
class TrieNode:
    def __init__(self):
        self.children = {}          # 字元 -> TrieNode
        self.is_end = False


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.is_end = True

    def _walk(self, s: str):
        node = self.root
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_end

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
```

`search` 與 `startsWith` 唯一的差別是是否檢查 `is_end`，抽出 `_walk` 共用。

#### 複雜度

每個操作 O(L)。空間 O(總字元數)（最壞情況無共同前綴）。

### 解法二：固定 26 格陣列（補充解法）

`children = [None] * 26`，以 `ord(ch) − 97` 索引。存取不需雜湊，在 C++/Java 中更快；代價是每個節點固定佔 26 個槽位，稀疏時浪費空間。Python 中 `dict` 通常同樣快且更省空間。

```python solution title="26 格陣列子節點"
class Trie:
    def __init__(self):
        self.children = [None] * 26
        self.is_end = False

    def insert(self, word: str) -> None:
        node = self
        for ch in word:
            i = ord(ch) - 97
            if node.children[i] is None:
                node.children[i] = Trie()
            node = node.children[i]
        node.is_end = True

    def _walk(self, s):
        node = self
        for ch in s:
            node = node.children[ord(ch) - 97]
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return bool(node and node.is_end)

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
```

## 解法比較

| 實作 | 查詢一步 | 每節點空間 | 適用 |
|---|---|---|---|
| `set` | O(L) 但無前綴查詢 | — | 只需完整匹配 |
| dict 子節點 | O(1) 雜湊 | 與實際子節點數成正比 | 字元集大或稀疏 |
| 26 格陣列 | O(1) 索引 | 固定 26 | 字元集小且稠密 |

## 知識遷移

**Trie 的辨識線索**：前綴查詢、自動補全、大量字串共享前綴、需要「邊走邊判斷」的字串匹配。

- [[0211]]：加入萬用字元 `.`，`search` 變成 DFS。
- [[0212]]：把整個字典建成 Trie，在網格 DFS 時同步走 Trie 以剪枝。
- **節點上附加資訊**：存 `count`（多少單字經過此前綴，LeetCode 677/1804）、存完整單字（[[0212]]）、存最佳候選（搜尋建議系統 LeetCode 1268）。
- **位元 Trie**：把整數的二進位當字串，求最大 XOR 對（LeetCode 421）——每一位貪婪地選相反的位元。

```python test
t = Trie()
t.insert("apple")
assert t.search("apple") is True
assert t.search("app") is False
assert t.startsWith("app") is True
t.insert("app")
assert t.search("app") is True
assert t.startsWith("b") is False
assert t.search("appl") is False and t.startsWith("apple") is True and t.startsWith("apples") is False
```
