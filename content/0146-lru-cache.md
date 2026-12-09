---
summary: O(1) 查詢靠雜湊表、O(1) 維護「最近使用順序」靠雙向鏈結串列；雜湊表存的是節點指標，讓任何節點都能 O(1) 被搬到最前面或刪除。
tags: [design, hash map, doubly linked list, OrderedDict]
---

## 題目本質

實作 LRU（Least Recently Used）快取，容量為 `capacity`：

- `get(key)`：存在則回傳值，否則 −1。**讀取也算「使用」**。
- `put(key, value)`：插入或更新；若超過容量，淘汰**最久未使用**的 key。
- 兩個操作都必須 **平均 O(1)**。

範例（容量 2）：`put(1,1); put(2,2); get(1)→1; put(3,3)`（淘汰 2）`; get(2)→-1; put(4,4)`（淘汰 1）`; get(1)→-1; get(3)→3; get(4)→4`

## 解法探索

### 需要哪些操作

| 需求 | 操作 |
|---|---|
| 依 key 找值 | 查詢 |
| 使用過的 key 變成「最新」 | 把任意元素移到一端 |
| 淘汰最舊的 | 從另一端刪除 |
| 插入新 key | 在「最新」端插入 |

逐一試資料結構：
- **雜湊表**：查詢 O(1)，但沒有順序。
- **陣列/串列按使用順序**：有順序，但「找到 key 並移到尾端」要 O(n)。
- **單向鏈結串列**：移動節點需要知道其前驅，找前驅 O(n)。
- **雙向鏈結串列**：只要**手上有節點的指標**，刪除與插入都是 O(1)。

> [!key]
> 雜湊表 `key → 節點`，負責 O(1) 找到節點；雙向鏈結串列負責 O(1) 調整順序。兩者合作，所有操作 O(1)。

### 解法一：雜湊表 + 雙向鏈結串列（核心解法）

#### 設計決策

- 兩個**哨兵節點** `left`（最舊端）與 `right`（最新端），串列永不為空，插入與刪除不需處理 None 的邊界。
- 節點中也存 `key`：淘汰最舊節點時，需要用它的 key 從雜湊表中刪除。
- 封裝兩個基本操作 `_remove(node)` 與 `_insert(node)`（插在 right 之前），其他邏輯都由它們組合。

```python solution title="雜湊表 + 雙向串列"
class Node:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.map = {}                              # key -> Node
        self.left, self.right = Node(), Node()     # left: 最舊端哨兵；right: 最新端哨兵
        self.left.next, self.right.prev = self.right, self.left

    def _remove(self, node: Node) -> None:
        node.prev.next, node.next.prev = node.next, node.prev

    def _insert(self, node: Node) -> None:         # 插在最新端
        prev = self.right.prev
        prev.next = node
        node.prev, node.next = prev, self.right
        self.right.prev = node

    def get(self, key: int) -> int:
        if key not in self.map:
            return -1
        node = self.map[key]
        self._remove(node)                         # 讀取 = 使用：移到最新端
        self._insert(node)
        return node.val

    def put(self, key: int, value: int) -> None:
        if key in self.map:
            self._remove(self.map[key])
        node = Node(key, value)
        self.map[key] = node
        self._insert(node)
        if len(self.map) > self.cap:
            lru = self.left.next                   # 最舊節點
            self._remove(lru)
            del self.map[lru.key]
```

**實作陷阱**
- `put` 已存在的 key 時要先移除舊節點，否則串列中會有兩個相同 key 的節點。
- 先插入再檢查容量、淘汰最舊者——順序反過來在「更新已存在的 key」時會誤淘汰。

#### 複雜度

`get`、`put` 皆 O(1)；空間 O(capacity)。

### 解法二：OrderedDict（補充解法）

Python 的 `collections.OrderedDict` 內部正是「雜湊表 + 雙向鏈結串列」，提供 `move_to_end` 與 `popitem(last=False)`。

```python solution title="OrderedDict"
class LRUCache:
    def __init__(self, capacity: int):
        self.cap = capacity
        self.od = OrderedDict()

    def get(self, key: int) -> int:
        if key not in self.od:
            return -1
        self.od.move_to_end(key)
        return self.od[key]

    def put(self, key: int, value: int) -> None:
        self.od[key] = value
        self.od.move_to_end(key)
        if len(self.od) > self.cap:
            self.od.popitem(last=False)            # 彈出最舊的
```

面試中通常會被要求不使用它，但說明「OrderedDict 就是這個設計」能展示理解深度。（Python 3.7+ 的一般 `dict` 雖保持插入順序，但沒有 O(1) 的「移到尾端」。）

## 解法比較

| 實作 | 程式量 | 面試接受度 | 學習價值 |
|---|---|---|---|
| 手寫雙向串列 | 多 | 標準答案 | 理解兩個結構如何互補 |
| OrderedDict | 少 | 視面試官 | 實務寫法 |

## 知識遷移

**組合資料結構的設計方法**：列出所有需要的操作與複雜度要求，找出每個結構擅長的部分，再用「指標/索引」把它們連起來。

- LFU 快取（LeetCode 460）：再加一層「頻率 → 雙向串列」的雜湊表，並維護最小頻率。
- [[0355]]：雜湊表 + 各使用者的推文串列 + 堆積合併。
- [[0981]]：雜湊表 + 有序串列 + 二分。
- [[0295]]：兩個堆積互補。
- O(1) 插入、刪除、隨機取值（LeetCode 380）：雜湊表存索引 + 陣列，刪除時與尾端交換——另一種「雜湊表存位置」的組合。

```python test
c = LRUCache(2)
c.put(1, 1); c.put(2, 2)
assert c.get(1) == 1
c.put(3, 3)
assert c.get(2) == -1
c.put(4, 4)
assert c.get(1) == -1 and c.get(3) == 3 and c.get(4) == 4
c = LRUCache(1)
c.put(2, 1); assert c.get(2) == 1
c.put(3, 2); assert c.get(2) == -1 and c.get(3) == 2
c = LRUCache(2)
c.put(2, 1); c.put(2, 2); assert c.get(2) == 2
c.put(1, 1); c.put(4, 1); assert c.get(2) == -1
import random
random.seed(5)
for _ in range(50):
    cap = random.randint(1, 4); c = LRUCache(cap); ref = []
    for _ in range(60):
        k = random.randint(1, 6)
        if random.random() < 0.5:
            hit = [p for p in ref if p[0] == k]
            exp = hit[0][1] if hit else -1
            if hit: ref.remove(hit[0]); ref.append(hit[0])
            assert c.get(k) == exp
        else:
            v = random.randint(1, 100)
            ref = [p for p in ref if p[0] != k] + [(k, v)]
            if len(ref) > cap: ref.pop(0)
            c.put(k, v)
```
