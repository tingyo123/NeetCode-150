---
summary: 兩棵樹相同 ⇔ 根值相同且左子樹相同且右子樹相同；同步遞迴兩棵樹，先處理「至少一個為空」的情況。
tags: [tree, recursion, simultaneous traversal]
---

## 題目本質

判斷兩棵二元樹 `p`、`q` 是否**結構相同且對應節點值相同**。

- 節點數各 `0 ≤ n ≤ 100`
- `[1,2,3]` vs `[1,2,3] → True`；`[1,2]` vs `[1,null,2] → False`（結構不同）

## 解法探索

### 同步遞迴

兩棵樹相同的遞迴定義：
- 兩者皆空 → 相同；
- 恰一者為空 → 不同；
- 皆非空 → 根值相等，且左子樹相同、右子樹相同。

> [!key]
> 把兩棵樹當作**一起走訪**：每一步比較同一位置上的兩個節點。邊界的處理順序很重要——必須先判斷空節點，才能存取 `.val`。

### 解法一：遞迴（核心解法）

```python solution title="同步遞迴 O(min(m,n))"
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        if not p and not q:
            return True
        if not p or not q or p.val != q.val:
            return False
        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)
```

`and` 的短路求值讓遇到第一個不同處就停止。時間 O(min(m, n))，空間 O(min(h₁, h₂))。

### 解法二：BFS 同步佇列（補充解法）

佇列中放成對的節點 `(a, b)`，套用相同的三種判斷。適合避免深遞迴。

```python solution title="成對 BFS"
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        dq = deque([(p, q)])
        while dq:
            a, b = dq.popleft()
            if not a and not b:
                continue
            if not a or not b or a.val != b.val:
                return False
            dq.append((a.left, b.left))
            dq.append((a.right, b.right))
        return True
```

### 補充：序列化後比較

把兩棵樹都序列化成**包含空節點標記**的前序字串再比較。必須包含空節點：只比較前序值序列，`[1,2]` 與 `[1,null,2]` 都是 `1,2`，會誤判。這個「序列化必須能唯一還原結構」的觀念在 [[0297]]、[[0572]] 中很重要。

```python solution title="含空節點標記的前序序列化"
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        def ser(node, out):
            if not node:
                out.append("#")               # 空節點標記不可省略
                return out
            out.append(str(node.val))
            ser(node.left, out)
            ser(node.right, out)
            return out

        return ser(p, []) == ser(q, [])
```

## 知識遷移

- **同步走訪兩棵樹**：對稱樹（LeetCode 101）是比較 `(a.left, b.right)` 與 `(a.right, b.left)`；合併兩棵樹（LeetCode 617）是同步走訪並建立新節點。
- [[0572]]：對 `root` 的每個節點呼叫本題。
- [[0226]]：鏡像——對稱樹 ⇔ 左子樹與「右子樹的鏡像」相同。

```python test
s = Solution()
assert s.isSameTree(build_tree([1,2,3]), build_tree([1,2,3])) is True
assert s.isSameTree(build_tree([1,2]), build_tree([1,None,2])) is False
assert s.isSameTree(build_tree([1,2,1]), build_tree([1,1,2])) is False
assert s.isSameTree(None, None) is True
assert s.isSameTree(build_tree([1]), None) is False
```
