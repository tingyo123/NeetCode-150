---
summary: 平衡需要每個節點的左右高度差 ≤ 1；後序遞迴一次回傳高度，若任一子樹已失衡就回傳哨兵值 −1 一路傳上去，避免重複計算。
tags: [tree, DFS, postorder, sentinel]
---

## 題目本質

判斷二元樹是否**高度平衡**：**每個節點**的左右子樹高度差都不超過 1。

- 節點數 `0 ≤ n ≤ 5000`
- `[3,9,20,null,null,15,7] → True`；`[1,2,2,3,3,null,null,4,4] → False`

注意是「每個節點」：根的左右高度差 ≤ 1 不足以保證平衡（例如兩側都是長鏈）。

## 解法探索

### 由上而下：直接照定義（過渡解法）

`isBalanced(root) = |h(left) − h(right)| ≤ 1 and isBalanced(left) and isBalanced(right)`。每個節點都呼叫一次 `h()`，而 `h()` 本身是 O(子樹大小)。平衡樹時 O(n log n)，鏈狀樹時 O(n²)。

```python solution title="由上而下 O(n²) 最壞"
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def h(node):
            return 0 if not node else 1 + max(h(node.left), h(node.right))
        if not root:
            return True
        return (abs(h(root.left) - h(root.right)) <= 1
                and self.isBalanced(root.left) and self.isBalanced(root.right))
```

瓶頸：同一棵子樹的高度被祖先們反覆計算。

### 由下而上：一次遞迴同時算高度與平衡

後序遞迴中，子樹的高度只算一次。要同時傳遞「是否平衡」，有兩種方式：
1. 回傳元組 `(是否平衡, 高度)`；
2. 用**哨兵值**：高度不可能是負數，所以用 −1 代表「已失衡」。

> [!key]
> 一旦某棵子樹失衡，整棵樹必失衡——−1 可以直接往上傳遞，並且**提早結束**對其他子樹的計算。

### 解法一：後序 + 哨兵 −1（核心解法）

```python solution title="由下而上 O(n)"
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):                       # 失衡時回傳 -1
            if not node:
                return 0
            lh = height(node.left)
            if lh == -1:
                return -1                       # 左子樹已失衡，不必再算右子樹
            rh = height(node.right)
            if rh == -1 or abs(lh - rh) > 1:
                return -1
            return 1 + max(lh, rh)

        return height(root) != -1
```

時間 O(n)，空間 O(h)。

### 解法二：回傳元組（補充寫法）

```python solution title="回傳 (balanced, height)"
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def dfs(node):
            if not node:
                return True, 0
            lb, lh = dfs(node.left)
            rb, rh = dfs(node.right)
            return lb and rb and abs(lh - rh) <= 1, 1 + max(lh, rh)
        return dfs(root)[0]
```

語意比哨兵值清楚，但沒有提早結束。兩者都是 O(n)。

## 解法比較

| 解法 | 時間 | 優點 |
|---|---|---|
| 由上而下 | O(n log n)～O(n²) | 直接對應定義 |
| 哨兵值 | O(n) | 可提早結束 |
| 元組 | O(n) | 可讀性最好 |

## 知識遷移

- **由上而下 vs. 由下而上**：當「父節點的判斷需要子樹的某個量」時，由下而上一次算好，避免祖先重複計算。這是樹形 DP 的基本動機。
- **哨兵值傳遞失敗**：用不可能出現的值（−1、None）表示「已失敗」，在遞迴中一路短路。
- **相關題目**：[[0104]]（高度）、[[0543]]（同樣後序回傳高度）、[[0098]]（由上而下傳範圍 vs. 由下而上傳 min/max 的對照）。

```python test
s = Solution()
assert s.isBalanced(build_tree([3,9,20,None,None,15,7])) is True
assert s.isBalanced(build_tree([1,2,2,3,3,None,None,4,4])) is False
assert s.isBalanced(None) is True
assert s.isBalanced(build_tree([1,2,2,3,None,None,3,4,None,None,4])) is False
assert s.isBalanced(build_tree([1,None,2,None,3])) is False
assert s.isBalanced(build_tree([1,2,3,4])) is True
```
