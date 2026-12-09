---
summary: 只要記錄空節點，單一前序序列就能唯一還原樹——反序列化時依同樣的前序順序消耗 token，遇到空標記就回傳 None。
tags: [tree, serialization, preorder, BFS, design]
---

## 題目本質

設計 `serialize(root) -> str` 與 `deserialize(data) -> TreeNode`，使得 `deserialize(serialize(root))` 還原出結構與值都相同的樹。格式自訂。

- 節點數 `0 ≤ n ≤ 10⁴`，`-1000 ≤ val ≤ 1000`（可能為負、可能重複）

## 解法探索

### 為什麼單一走訪序列通常不夠

[[0105]] 需要**兩種**走訪序列才能重建樹，因為單一序列遺失了結構：前序 `[1,2]` 可以是 2 在左、也可以是 2 在右。

缺少的資訊是：**子樹在哪裡結束**。若把空節點也明確寫出來，結構就完整了：

```diagram title="加入空節點標記（#）"
    1              前序：1, 2, #, #, 3, 4, #, #, 5, #, #
   / \
  2   3            [1,2]（2 在左）：1, 2, #, #, #
     / \           [1,null,2]   ：1, #, 2, #, #
    4   5
```

> [!key]
> 有了空標記，前序序列可以**無歧義地遞迴解析**：讀到一個值就建立節點，接著遞迴解析它的左子樹、再解析右子樹；讀到 `#` 就回傳 None。每個 token 都被精確消耗一次。

值可能為負或多位數，所以需要分隔符（`,`），見 [[0271]] 對分隔問題的討論。這裡值只會是整數、空標記 `#` 不會與數字混淆，所以逗號分隔即可唯一切分。

### 解法一：前序 DFS + 空標記（核心解法）

```python solution title="前序遞迴"
class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        out = []

        def dfs(node):
            if not node:
                out.append("#")
                return
            out.append(str(node.val))
            dfs(node.left)
            dfs(node.right)

        dfs(root)
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        tokens = iter(data.split(","))

        def build():
            t = next(tokens)
            if t == "#":
                return None
            node = TreeNode(int(t))
            node.left = build()            # 與序列化的順序完全對稱
            node.right = build()
            return node

        return build()
```

**正確性**：對樹的結構歸納——`build()` 消耗的 token 恰好是 `dfs` 對同一棵子樹輸出的 token。序列化與反序列化是同一個遞迴的兩個方向。

時間 O(n)，空間 O(n)（輸出字串）+ O(h)（遞迴）。對於深度 10⁴ 的鏈狀樹，Python 的遞迴需要調高上限；LeetCode 環境可通過。

### 解法二：BFS 層序（補充解法：LeetCode 的格式）

LeetCode 本身用層序表示樹（`[1,2,3,null,null,4,5]`）。用佇列逐層輸出，每個非空節點輸出其兩個孩子（含空）。反序列化時同樣用佇列，依序為每個節點分配兩個孩子。不受遞迴深度限制。

```python solution title="BFS 層序"
class Codec:
    def serialize(self, root: Optional[TreeNode]) -> str:
        if not root:
            return ""
        out, q = [], deque([root])
        while q:
            node = q.popleft()
            if node:
                out.append(str(node.val))
                q.append(node.left)
                q.append(node.right)
            else:
                out.append("#")
        return ",".join(out)

    def deserialize(self, data: str) -> Optional[TreeNode]:
        if not data:
            return None
        tokens = data.split(",")
        root = TreeNode(int(tokens[0]))
        q, i = deque([root]), 1
        while q:
            node = q.popleft()
            for side in ("left", "right"):     # 依序為每個節點分配兩個孩子
                if tokens[i] != "#":
                    child = TreeNode(int(tokens[i]))
                    setattr(node, side, child)
                    q.append(child)
                i += 1
        return root
```

尾端的大量 `#` 可以修剪以縮短字串（LeetCode 的表示法就是這麼做），反序列化時把越界視為 `#` 即可。

## 解法比較

| 格式 | 遞迴 | 輸出長度 | 特點 |
|---|---|---|---|
| 前序 + 空標記 | 需要 | 2n+1 個 token | 最簡潔、序列化/反序列化完全對稱 |
| 層序 + 空標記 | 不需要 | 2n+1 個 token（可修剪尾端） | 人類可讀、與 LeetCode 一致 |

兩者都輸出 n 個值 + n+1 個空標記（n 個節點的二元樹恰有 n+1 個空指標）。

## 知識遷移

- **序列化 = 使結構資訊顯式化**：任何能讓解碼唯一的格式都可以。[[0271]]（長度前綴解決分隔問題）、[[0572]]（序列化後比對子樹）。
- **序列化 BST**（LeetCode 449）：BST 的前序本身就足以還原（用 [[0098]] 的上下界判斷子樹邊界），不需要空標記——更緊湊。
- N 叉樹的序列化：記錄每個節點的孩子數，或用括號表示巢狀。
- **相關題目**：[[0105]]（兩種走訪才能重建）、[[0100]]、[[0102]]。

```python test
c = Codec()
for arr in [[1,2,3,None,None,4,5], [], [1], [1,2], [1,None,2], [-1,-2,-3,None,1000], [5,5,5,5,None,None,5]]:
    root = build_tree(arr)
    assert tree_to_arr(c.deserialize(c.serialize(root))) == arr, arr
deep = build_tree([1] + [None, 1] * 300)
assert tree_to_arr(c.deserialize(c.serialize(deep))) == tree_to_arr(deep)
```
