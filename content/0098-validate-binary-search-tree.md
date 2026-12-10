---
summary: BST 的約束是「整棵左子樹 < 節點 < 整棵右子樹」，不只是比較孩子；由上而下傳遞每個節點的合法區間 (lo, hi)，或利用中序走訪必須嚴格遞增。
tags: [BST, DFS, range constraint, inorder]
---

## 題目本質

判斷二元樹是否為**有效的 BST**：

- 左子樹中**所有**節點值 < 節點值；
- 右子樹中**所有**節點值 > 節點值；
- 左右子樹本身也是 BST。

（嚴格不等：有重複值即無效。）

- 節點數 `1 ≤ n ≤ 10⁴`，`-2³¹ ≤ val ≤ 2³¹ − 1`
- `[2,1,3] → True`；`[5,1,4,null,null,3,6] → False`（右孩子 4 < 根 5）

## 解法探索

### 常見錯誤：只比較父子

檢查 `left.val < node.val < right.val` 對每個節點成立是**不夠**的：

```diagram title="每對父子都合法，但不是 BST"
      5
     / \
    4   6
       / \
      3   7      ← 3 < 6 合法，但 3 在 5 的右子樹，必須 > 5
```

約束是**跨層**的：一個節點受到所有祖先的限制。

### 兩種方式表達跨層約束

1. **由上而下傳遞區間**：每個節點的合法值落在一個開區間 `(lo, hi)`。走到左孩子時上界收緊為父值，走到右孩子時下界收緊為父值。
2. **中序走訪**：BST ⇔ 中序序列嚴格遞增。這是 BST 定義的等價形式。

### 解法一：傳遞區間（核心解法）

> [!key]
> 根的區間為 `(−∞, +∞)`。節點 v 的區間為 `(lo, hi)` 時，左孩子為 `(lo, v.val)`、右孩子為 `(v.val, hi)`。每個節點檢查 `lo < v.val < hi`。

```python solution title="區間約束 DFS"
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def valid(node, lo, hi):
            if not node:
                return True
            if not (lo < node.val < hi):
                return False
            return valid(node.left, lo, node.val) and valid(node.right, node.val, hi)

        return valid(root, float("-inf"), float("inf"))
```

**邊界值**：節點值可能是 `-2³¹` 或 `2³¹−1`。若用 `INT_MIN/INT_MAX` 當初始界線，在嚴格不等下會誤判；用 ±∞（或 `None` 表示無界）可避免。

時間 O(n)，空間 O(h)。

### 解法二：中序走訪嚴格遞增（核心解法）

#### 為什麼等價

中序走訪順序是「左子樹 → 根 → 右子樹」。若樹是 BST，左子樹全 < 根 < 右子樹全，遞迴下去整個序列遞增。反過來，若中序序列遞增，對任一節點，其左子樹的值都在序列中它的前面（較小）、右子樹在後面（較大），滿足 BST 定義。

只需記住「上一個造訪的值」，不需要存整個序列。用迭代中序避免遞迴深度問題，並可提早結束：

```python solution title="迭代中序 + 前驅比較"
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack, prev = [], None
        node = root
        while stack or node:
            while node:                       # 一路往左
                stack.append(node)
                node = node.left
            node = stack.pop()
            if prev is not None and node.val <= prev:
                return False                  # 不是嚴格遞增
            prev = node.val
            node = node.right
        return True
```

時間 O(n)，空間 O(h)。

### 補充：由下而上回傳 (min, max)

後序遞迴回傳子樹的最小值與最大值，在節點處檢查 `max(left) < v < min(right)`。也是 O(n)，展示了與解法一相反的資訊流向；在「找最大的 BST 子樹」（LeetCode 333）這類需要合併子樹資訊的題目中更適用。

```python solution title="後序回傳 (是否合法, 最小值, 最大值)"
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def walk(node):                       # 回傳 (子樹是否為 BST, 子樹最小值, 子樹最大值)
            if not node:
                return True, inf, -inf        # 空樹：最小 +∞、最大 −∞，任何比較都成立
            lok, lmin, lmax = walk(node.left)
            rok, rmin, rmax = walk(node.right)
            ok = lok and rok and lmax < node.val < rmin
            return ok, min(lmin, node.val), max(rmax, node.val)

        return walk(root)[0]
```

## 解法比較

| 解法 | 資訊流向 | 特點 |
|---|---|---|
| 傳遞區間 | 上 → 下 | 直接表達約束，最易推廣 |
| 中序遞增 | 走訪順序 | 利用 BST 的等價定義 |
| 回傳 min/max | 下 → 上 | 適合需要子樹統計的變形 |

## 知識遷移

- **BST ⇔ 中序遞增**：[[0230]]（第 k 小＝中序第 k 個）、修復兩個被交換的節點（LeetCode 99：找中序中的逆序對）、BST 轉排序雙向串列。
- **區間約束往下傳**：由前序序列建構 BST（LeetCode 1008）時，用同樣的上下界判斷下一個值屬於哪棵子樹；[[0105]] 則用中序位置劃分。
- **相關題目**：[[1448]]（傳遞路徑狀態）、[[0235]]（BST 性質）、[[0230]]。

```python test
s = Solution()
assert s.isValidBST(build_tree([2,1,3])) is True
assert s.isValidBST(build_tree([5,1,4,None,None,3,6])) is False
assert s.isValidBST(build_tree([5,4,6,None,None,3,7])) is False
assert s.isValidBST(build_tree([2,2,2])) is False
assert s.isValidBST(build_tree([1,1])) is False
assert s.isValidBST(build_tree([2147483647])) is True
assert s.isValidBST(build_tree([-2147483648,None,2147483647])) is True
assert s.isValidBST(build_tree([3,1,5,0,2,4,6])) is True
```
