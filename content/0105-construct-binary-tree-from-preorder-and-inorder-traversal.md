---
summary: 前序第一個是根；在中序中找到根的位置，左邊是左子樹、右邊是右子樹，其長度又決定前序如何切分——遞迴建構，用雜湊表把找根降到 O(1)。
tags: [tree, recursion, divide and conquer, hash map]
---

## 題目本質

給定二元樹的前序 `preorder` 與中序 `inorder` 走訪序列，重建並回傳這棵樹。

- `1 ≤ n ≤ 3000`，值**互異**
- `preorder=[3,9,20,15,7], inorder=[9,3,15,20,7] → [3,9,20,null,null,15,7]`

## 解法探索

### 兩種序列各自提供什麼

- **前序**（根 → 左 → 右）：第一個元素一定是根；但不知道左子樹在哪裡結束。
- **中序**（左 → 根 → 右）：根的位置把序列切成左右子樹；但不知道誰是根。

> [!key]
> 用前序確定根，再到中序找根的位置 `mid`，得到左子樹大小 `L = mid − in_start`。
> 前序中，根後面的 L 個元素是左子樹的前序，其餘是右子樹的前序。左右子樹又是同樣的問題。

```diagram title="切分示意"
preorder:  [ 3 | 9 | 20 15 7 ]      根 | 左子樹(1) | 右子樹(3)
inorder:   [ 9 | 3 | 15 20 7 ]      左子樹(1) | 根 | 右子樹(3)
```

值互異是必要條件：若有重複值，「在中序中找根」可能有多個位置，樹不唯一。

### 解法一：遞迴 + 中序索引表（核心解法）

每次在中序中線性尋找根會讓總時間變成 O(n²)（鏈狀樹時）。預先建立 `value → inorder 索引` 的雜湊表即可 O(1) 定位。

另一個優化：**前序的使用順序恰好就是遞迴建構的順序**（先根、再整棵左子樹、再整棵右子樹）。所以不必傳前序的區間，只要用一個全域指標依序取下一個值當根即可。

```python solution title="遞迴 O(n)"
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        idx = {v: i for i, v in enumerate(inorder)}
        it = iter(preorder)                     # 依序取用前序：恰為建構順序

        def build(lo, hi):                      # 以 inorder[lo:hi] 建構子樹
            if lo >= hi:
                return None
            root_val = next(it)
            mid = idx[root_val]
            root = TreeNode(root_val)
            root.left = build(lo, mid)          # 必須先建左子樹，才會依序消耗前序
            root.right = build(mid + 1, hi)
            return root

        return build(0, len(inorder))
```

**順序陷阱**：`root.left` 必須在 `root.right` 之前建構——前序中左子樹的元素排在右子樹之前。

時間 O(n)，空間 O(n)（雜湊表 + 遞迴深度最壞 O(n)）。

### 解法二：切片遞迴（過渡解法：最直觀）

直接對應「切分示意」，每層建立新的切片。

```python solution title="切片遞迴 O(n²)"
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        if not preorder:
            return None
        root = TreeNode(preorder[0])
        mid = inorder.index(preorder[0])
        root.left = self.buildTree(preorder[1:mid + 1], inorder[:mid])
        root.right = self.buildTree(preorder[mid + 1:], inorder[mid + 1:])
        return root
```

`index` 與切片都是 O(n)，鏈狀樹時總計 O(n²)。n = 3000 仍可通過，但解法一把同一個想法做到線性。

### 補充：迭代 + 堆疊

依前序逐一建立節點，堆疊保存「還在等待右孩子」的祖先鏈；用中序指標判斷何時該從左鏈轉向右孩子。O(n) 且沒有遞迴，但不直觀，屬於延伸練習。

```python solution title="迭代 + 堆疊 O(n)"
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        root = TreeNode(preorder[0])
        stack = [root]                        # 還在等待右孩子的祖先鏈
        j = 0                                 # 中序指標：下一個「左子樹已完成」的節點
        for v in preorder[1:]:
            node = TreeNode(v)
            parent = stack[-1]
            if parent.val != inorder[j]:      # 堆疊頂的左子樹還沒結束：新節點是它的左孩子
                parent.left = node
            else:
                while stack and stack[-1].val == inorder[j]:   # 左鏈結束：沿中序往回找到要接右孩子的祖先
                    parent = stack.pop()
                    j += 1
                parent.right = node
            stack.append(node)
        return root
```

## 解法比較

| 解法 | 時間 | 空間 | 特點 |
|---|---|---|---|
| 切片遞迴 | O(n²) | O(n²) 最壞 | 最貼近推導 |
| 索引表 + 前序指標 | O(n) | O(n) | 標準解 |
| 迭代堆疊 | O(n) | O(n) | 無遞迴 |

## 知識遷移

- **哪些走訪組合能唯一確定一棵樹？** 前序+中序、後序+中序都可以（中序提供左右劃分）。前序+後序在一般二元樹上**不唯一**（只有一個孩子時分不清是左是右），除非是滿二元樹（LeetCode 889）。
- 由中序與後序建構（LeetCode 106）：後序的**最後一個**是根，從後往前取值，並**先建右子樹**。
- 由前序建構 BST（LeetCode 1008）：BST 的中序就是排序後的前序，或直接用 [[0098]] 的上下界。
- [[0297]]：若允許在序列中加入空節點標記，單一前序就能唯一確定樹。

```python test
s = Solution()
assert tree_to_arr(s.buildTree([3,9,20,15,7], [9,3,15,20,7])) == [3,9,20,None,None,15,7]
assert tree_to_arr(s.buildTree([-1], [-1])) == [-1]
assert tree_to_arr(s.buildTree([1,2,3], [3,2,1])) == [1,2,None,3]
assert tree_to_arr(s.buildTree([1,2,3], [1,2,3])) == [1,None,2,None,3]
import random
random.seed(47)
def pre(n): return [n.val] + pre(n.left) + pre(n.right) if n else []
def ino(n): return ino(n.left) + [n.val] + ino(n.right) if n else []
for _ in range(100):
    vals = random.sample(range(100), random.randint(1, 15))
    root = None
    for v in vals:                      # 隨機形狀：隨機插入位置
        node = TreeNode(v)
        if not root: root = node; continue
        cur = root
        while True:
            side = random.choice(("left", "right"))
            if getattr(cur, side) is None: setattr(cur, side, node); break
            cur = getattr(cur, side)
    t = s.buildTree(pre(root), ino(root))
    assert tree_to_arr(t) == tree_to_arr(root)
```
