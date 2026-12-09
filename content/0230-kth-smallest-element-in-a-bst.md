---
summary: BST 的中序走訪就是遞增序列，第 k 小＝中序的第 k 個節點；迭代中序可在第 k 個時立刻停止，O(h + k)。
tags: [BST, inorder, early stop, order statistics]
---

## 題目本質

回傳 BST 中第 `k` 小的值（1-indexed）。

- 節點數 `1 ≤ n ≤ 10⁴`，`1 ≤ k ≤ n`
- `[3,1,4,null,2], k=1 → 1`；`[5,3,6,2,4,null,null,1], k=3 → 3`
- 進階：若 BST 經常被插入/刪除，且需要頻繁查詢第 k 小，如何優化？

## 解法探索

### 不要排序：BST 已經有序

收集所有值再排序是 O(n log n)，忽略了 BST 結構。BST 的中序走訪本身就是遞增序列（[[0098]] 的等價定義），所以**中序的第 k 個節點就是答案**。

> [!key]
> 中序走訪 + 計數，數到 k 就停。迭代版本可以自然地提早停止：先往左走 h 步到最小值，再取 k 個，共 O(h + k)。

### 解法一：迭代中序 + 提早結束（核心解法）

```python solution title="迭代中序 O(h + k)"
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack, node = [], root
        while True:
            while node:                       # 走到目前子樹的最小值
                stack.append(node)
                node = node.left
            node = stack.pop()                # 依遞增順序取出
            k -= 1
            if k == 0:
                return node.val
            node = node.right
```

迭代中序的不變量：堆疊中是「已經往左走過、但自己還沒被輸出」的祖先鏈。每次 pop 出的都是剩餘節點中的最小值。

時間 O(h + k)，空間 O(h)。

### 解法二：遞迴中序（補充寫法）

```python solution title="遞迴中序 + 計數"
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        self.k, self.ans = k, None

        def inorder(node):
            if not node or self.ans is not None:
                return
            inorder(node.left)
            self.k -= 1
            if self.k == 0:
                self.ans = node.val
                return
            inorder(node.right)

        inorder(root)
        return self.ans
```

遞迴版要用全域/成員變數傳遞計數，提早結束也需要額外判斷，迭代版更直接。

### 進階：頻繁修改 + 查詢 → 子樹大小

在每個節點額外存 `size`（子樹節點數）。查詢第 k 小時：
- 若 `size(left) ≥ k`，答案在左子樹；
- 若 `size(left) == k − 1`，答案是當前節點；
- 否則到右子樹找第 `k − size(left) − 1` 小。

每次查詢 O(h)，插入/刪除時沿路徑更新 size 也是 O(h)。配合平衡 BST（紅黑樹、AVL）即為 O(log n)，這個結構稱為**順序統計樹（order statistic tree）**。

## 解法比較

| 解法 | 時間 | 適用 |
|---|---|---|
| 收集 + 排序 | O(n log n) | 忽略 BST 性質 |
| 中序（完整） | O(n) | 簡單 |
| 迭代中序提早停 | O(h + k) | 單次查詢最佳 |
| 子樹大小增強 | 每次 O(h) | 頻繁查詢與修改 |

## 知識遷移

- **中序走訪的迭代模板**（本題與 [[0098]] 共用）是 BST 題的核心工具；BST 迭代器（LeetCode 173）就是把它拆成 `next()` 與 `hasNext()`。
- **第 k 小的其他工具**：堆積（[[0215]]、[[0703]]）、快速選擇（[[0215]]）、二分答案（有序矩陣第 k 小）。選擇依據是資料的結構——BST 已經有序，中序最自然。
- **增強資料結構**：在節點中額外維護子樹統計（大小、總和、最大值），是線段樹、順序統計樹的共同思想。

```python test
s = Solution()
assert s.kthSmallest(build_tree([3,1,4,None,2]), 1) == 1
assert s.kthSmallest(build_tree([5,3,6,2,4,None,None,1]), 3) == 3
t = build_tree([5,3,6,2,4,None,None,1])
assert [s.kthSmallest(t, k) for k in range(1, 7)] == [1,2,3,4,5,6]
assert s.kthSmallest(build_tree([1,None,2]), 2) == 2
```
