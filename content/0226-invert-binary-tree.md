---
summary: 鏡像一棵樹＝交換根的左右子樹，再分別鏡像兩棵子樹；每個節點只需交換一次，DFS 或 BFS 任一順序皆可。
tags: [tree, recursion, DFS, BFS]
---

## 題目本質

將二元樹左右翻轉（鏡像），回傳根節點。

- 節點數 `0 ≤ n ≤ 100`
- `[4,2,7,1,3,6,9] → [4,7,2,9,6,3,1]`

```diagram title="翻轉前後"
     4                4
   /   \            /   \
  2     7    →     7     2
 / \   / \        / \   / \
1   3 6   9      9   6 3   1
```

## 解法探索

### 從定義出發

鏡像樹的定義是遞迴的：`mirror(root)` 的左子樹是 `mirror(root.right)`、右子樹是 `mirror(root.left)`。這直接給出遞迴解。

更進一步觀察：**每個節點都只需要交換自己的兩個孩子一次**，交換順序無關緊要——先交換父節點再處理子節點（前序）、或先處理子節點再交換（後序）、或用佇列逐層處理（BFS），結果都一樣。這說明本題本質上是「**走訪每個節點並做一個局部操作**」。

（中序走訪要小心：處理完左子樹後交換，原本的左子樹跑到右邊，接著「處理右子樹」會再處理一次同一棵——必須改成再處理一次 `left`。）

### 解法一：遞迴 DFS（核心解法）

```python solution title="遞迴 O(n)"
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if not root:
            return None
        root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
        return root
```

Python 的元組賦值先計算右側兩個遞迴呼叫，再一次賦值，因此不需要暫存變數。

時間 O(n)，空間 O(h)（遞迴深度，h 為樹高；最壞退化成鏈時 O(n)）。

### 解法二：迭代 BFS（補充解法）

```python solution title="BFS 佇列"
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        q = deque([root]) if root else deque()
        while q:
            node = q.popleft()
            node.left, node.right = node.right, node.left
            if node.left:
                q.append(node.left)
            if node.right:
                q.append(node.right)
        return root
```

把 `deque` 換成串列並用 `pop()` 就是迭代 DFS。迭代版不受遞迴深度限制，在非常深的樹上更安全。空間 O(w)，w 為最大寬度。

## 知識遷移

**樹的遞迴思維**：把問題拆成「對根做什麼」+「對左右子樹遞迴做同樣的事」，並信任遞迴會處理好子樹。這是本分類所有題目的基礎。

- [[0104]]、[[0543]]、[[0110]]：遞迴回傳子樹的資訊（高度），在根處合併。
- [[0100]]：兩棵樹同步遞迴；對稱樹（LeetCode 101）＝ 判斷左子樹是否為右子樹的鏡像，和本題正好相關。
- [[0102]]：BFS 逐層處理的標準形式。

```python test
s = Solution()
assert tree_to_arr(s.invertTree(build_tree([4,2,7,1,3,6,9]))) == [4,7,2,9,6,3,1]
assert tree_to_arr(s.invertTree(build_tree([2,1,3]))) == [2,3,1]
assert s.invertTree(None) is None
assert tree_to_arr(s.invertTree(build_tree([1,2]))) == [1,None,2]
```
