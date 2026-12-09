---
summary: BST 中，若 p、q 都比當前節點小就往左、都比它大就往右；第一個讓兩者「分開」（或等於其一）的節點就是 LCA——只走一條路徑，O(h)。
tags: [BST, LCA, split point]
---

## 題目本質

在**二元搜尋樹**中找出兩個節點 `p`、`q` 的最低共同祖先（LCA）：同時是兩者祖先、且深度最深的節點。一個節點可以是自己的祖先。

- 節點數 `2 ≤ n ≤ 10⁵`，值互異；`p ≠ q` 且都在樹中
- `root=[6,2,8,0,4,7,9,null,null,3,5]`：`p=2, q=8 → 6`；`p=2, q=4 → 2`

## 解法探索

### LCA 的位置特徵

從根往下看，對任一節點 v：
- 若 p、q 都在 v 的左子樹 → LCA 在左子樹中，更深；
- 都在右子樹 → LCA 在右子樹中；
- 一個在左、一個在右，或其中之一就是 v → **v 就是 LCA**（再往下任何一側都會失去其中一個）。

一般二元樹要判斷「p 在哪一側」需要搜尋整棵子樹。但 **BST 的值直接告訴我們方向**：

> [!key]
> `p.val, q.val < v.val` → 都在左邊；`> v.val` → 都在右邊；否則 v 是**分岔點**，即 LCA。

從根出發沿一條路徑往下，時間 O(h)。

### 解法一：迭代（核心解法）

```python solution title="BST 分岔點 O(h) / O(1)"
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        node = root
        while node:
            if p.val < node.val and q.val < node.val:
                node = node.left
            elif p.val > node.val and q.val > node.val:
                node = node.right
            else:
                return node                   # 分岔，或 node 就是 p / q
        return None
```

**正確性**：不變量「LCA 在 node 的子樹中」。初始為根，成立。兩者同側時，LCA 也在那一側（另一側不含 p、q），移動後仍成立。分岔時，node 是包含兩者的最深節點。

時間 O(h)（平衡時 O(log n)，鏈狀 O(n)），空間 O(1)。

### 解法二：遞迴（補充寫法）

```python solution title="遞迴"
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        if p.val < root.val and q.val < root.val:
            return self.lowestCommonAncestor(root.left, p, q)
        if p.val > root.val and q.val > root.val:
            return self.lowestCommonAncestor(root.right, p, q)
        return root
```

尾遞迴，空間 O(h)。

### 對照：一般二元樹的 LCA（LeetCode 236）

沒有 BST 性質時，無法從值判斷方向，只能後序搜尋：

```python title="一般二元樹 LCA（對照用）"
def lca(root, p, q):
    if not root or root is p or root is q:
        return root
    left, right = lca(root.left, p, q), lca(root.right, p, q)
    if left and right:
        return root          # 兩側各找到一個：root 為分岔點
    return left or right
```

O(n) 時間——需要走訪整棵樹。比較兩者，能清楚看見 **BST 性質換來的是「免搜尋的方向判斷」**。

## 知識遷移

- **BST 性質 = 每個節點都是一次二分**：[[0704]] 的二分在樹上就是沿路徑往下；[[0098]]（驗證 BST）、[[0230]]（第 k 小）、BST 的插入/刪除都依賴它。
- **分岔點思維**：區間查詢中，線段樹查詢也會在某個節點「分岔」到兩側。
- 二元提升（binary lifting）：在一般樹上需要大量 LCA 查詢時，預處理 O(n log n)、每次 O(log n)。

```python test
s = Solution()
root = build_tree([6,2,8,0,4,7,9,None,None,3,5])
f = lambda v: find_node(root, v)
assert s.lowestCommonAncestor(root, f(2), f(8)).val == 6
assert s.lowestCommonAncestor(root, f(2), f(4)).val == 2
assert s.lowestCommonAncestor(root, f(3), f(5)).val == 4
assert s.lowestCommonAncestor(root, f(0), f(5)).val == 2
assert s.lowestCommonAncestor(root, f(7), f(9)).val == 8
r2 = build_tree([2,1])
assert s.lowestCommonAncestor(r2, find_node(r2, 2), find_node(r2, 1)).val == 2
```
