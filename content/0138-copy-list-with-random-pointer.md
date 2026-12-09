---
summary: 難點是 random 可能指向「還沒複製的節點」；建立「舊節點 → 新節點」的映射（雜湊表，或把新節點插在舊節點後面）就能在任何時刻找到對應的新節點。
tags: [linked list, hash map, deep copy, interleaving]
---

## 題目本質

每個節點有 `val`、`next`，以及可能指向任意節點或 `None` 的 `random`。建立整個串列的**深拷貝**：新串列的所有指標都必須指向新節點，不得指向原串列。

- `0 ≤ n ≤ 1000`
- 原串列在函式結束後必須保持不變（就地修改的解法要記得還原）。

```python title="節點定義（LeetCode 提供）"
class Node:
    def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
        self.val = int(x)
        self.next = next
        self.random = random
```

## 解法探索

### 為什麼一次走訪不夠

沿著 `next` 依序複製，複製節點 A 時，`A.random` 可能指向**後面還沒被建立**的節點 B。新的 `A'.random` 應該指向 `B'`，但 `B'` 還不存在。

核心需求：**給定舊節點，找到對應的新節點**。有了這個映射，random 指標的複製就只是 `new(A).random = new(A.random)`。

### 解法一：雜湊表兩次走訪（核心解法）

1. 第一輪：為每個舊節點建立新節點，存入 `old_to_new`。
2. 第二輪：依映射接上 `next` 與 `random`。

`old_to_new[None] = None` 讓空指標不必特判。

```python solution title="雜湊表 O(n) / O(n)"
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        old_to_new = {None: None}
        cur = head
        while cur:
            old_to_new[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            copy = old_to_new[cur]
            copy.next = old_to_new[cur.next]
            copy.random = old_to_new[cur.random]
            cur = cur.next
        return old_to_new[head]
```

時間 O(n)，空間 O(n)。

這也可以寫成**遞迴 + 備忘**：`clone(node)` 若已在表中直接回傳，否則建立新節點、先存入表、再遞迴設定 next 與 random。與 [[0133]] 的圖複製完全相同——本題其實就是一張「每個節點出度 ≤ 2」的圖。

### 解法二：交錯插入，O(1) 額外空間（核心解法）

#### 思路推導

雜湊表的作用是「從舊節點找到新節點」。如果讓新節點**緊跟在舊節點後面**，`A.next` 就是 `A'`——映射直接編碼在串列結構中，不需要額外空間。

```diagram title="三個步驟"
原始：     A → B → C
1. 插入：  A → A' → B → B' → C → C'
2. random：A'.random = A.random.next   （A.random 的下一個就是它的複本）
3. 拆分：  A → B → C   與   A' → B' → C'
```

```python solution title="交錯插入 O(n) / O(1)"
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        if not head:
            return None
        cur = head                              # 1. 每個節點後插入複本
        while cur:
            cur.next = Node(cur.val, cur.next)
            cur = cur.next.next
        cur = head                              # 2. 設定複本的 random
        while cur:
            if cur.random:
                cur.next.random = cur.random.next
            cur = cur.next.next
        new_head = head.next                    # 3. 拆分並還原原串列
        cur = head
        while cur:
            copy = cur.next
            cur.next = copy.next                # 還原原串列
            copy.next = copy.next.next if copy.next else None
            cur = cur.next
        return new_head
```

**為何步驟 2、3 不能合併？** 拆分會破壞「`X.next` 是 `X'`」的結構；若邊設 random 邊拆分，後面節點的 random 若指向已拆分的前面節點，`.next` 已不再是複本。所以必須全部 random 設好後再拆。

時間 O(n)，額外空間 O(1)（不計輸出）。

## 解法比較

| 解法 | 額外空間 | 修改原串列 | 推廣性 |
|---|---|---|---|
| 雜湊表 | O(n) | 否 | 任意圖結構的深拷貝 |
| 交錯插入 | O(1) | 暫時（最後還原） | 只適用於鏈狀結構 |

## 知識遷移

- **深拷貝的通用模式**：維護「原物件 → 複本」映射，先建立複本並登記，再處理其引用。這也是 Python `copy.deepcopy` 的 `memo` 參數的用途——用來處理循環引用。
- [[0133]]：圖的深拷貝，同一模式 + BFS/DFS。
- **把資訊編碼進現有結構以省空間**：交錯插入與 [[0287]]、「原地標記負數」等技巧同類——用結構本身記錄映射或狀態。

```python setup
class Node:
    def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
        self.val = int(x)
        self.next = next
        self.random = random

def build_random(pairs):
    nodes = [Node(v) for v, _ in pairs]
    for i, (_, r) in enumerate(pairs):
        if i + 1 < len(nodes): nodes[i].next = nodes[i + 1]
        nodes[i].random = nodes[r] if r is not None else None
    return nodes[0] if nodes else None, nodes

def dump(head):
    nodes, cur = [], head
    while cur:
        nodes.append(cur); cur = cur.next
    idx = {id(n): i for i, n in enumerate(nodes)}
    return [[n.val, idx[id(n.random)] if n.random else None] for n in nodes], nodes
```

```python test
s = Solution()
for case in [[[7,None],[13,0],[11,4],[10,2],[1,0]], [[1,1],[2,1]], [[3,None],[3,0],[3,None]], [], [[5,0]]]:
    head, orig_nodes = build_random(case)
    before, _ = dump(head)
    copy = s.copyRandomList(head)
    got, copy_nodes = dump(copy)
    assert got == [list(p) for p in case], got
    assert not ({id(n) for n in copy_nodes} & {id(n) for n in orig_nodes})   # 沒有共用節點
    after, _ = dump(head)
    assert after == before                                                    # 原串列未被破壞
```
