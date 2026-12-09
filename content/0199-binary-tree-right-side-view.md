---
summary: 從右邊看到的是「每一層最右邊的節點」；分層 BFS 取每層最後一個，或 DFS 先右後左、每層第一次到達時記錄。
tags: [tree, BFS, DFS, level order]
---

## 題目本質

站在二元樹右側往左看，由上到下回傳看得到的節點值。

- 節點數 `0 ≤ n ≤ 100`
- `[1,2,3,null,5,null,4] → [1,3,4]`；`[1,2,3,4] → [1,3,4]`（第 3 層只有左側的 4，從右邊仍看得到它）

## 解法探索

### 「看得到」的精確意義

不是「一路往右走」——第二個例子中，第 3 層唯一的節點 4 在左子樹，從右側依然看得到。所以正確定義是：

> [!key]
> 每一層中**最右邊**的那個節點。

問題化為 [[0102]] 的層序走訪，每層取最後一個。

### 解法一：分層 BFS（核心解法）

```python solution title="BFS 取每層最後一個"
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        if not root:
            return []
        res, q = [], deque([root])
        while q:
            n = len(q)
            for i in range(n):
                node = q.popleft()
                if i == n - 1:                # 本層最後一個
                    res.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
        return res
```

時間 O(n)，空間 O(w)。

### 解法二：DFS 先右後左（核心解法）

#### 思路推導

前序 DFS 若**先走右子樹**，則每一層**第一個**被造訪到的節點就是最右邊的節點。用 `len(res)` 記錄「已經看過幾層」：當深度 `d == len(res)` 時，表示第一次到達這一層。

```python solution title="DFS 先右後左"
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        res = []

        def dfs(node, d):
            if not node:
                return
            if d == len(res):                 # 第一次到達深度 d
                res.append(node.val)
            dfs(node.right, d + 1)            # 先右
            dfs(node.left, d + 1)

        dfs(root, 0)
        return res
```

**為何正確**：先右後左的前序走訪中，同一深度的節點被造訪的順序就是由右到左。

時間 O(n)，空間 O(h)。

## 解法比較

| 解法 | 空間 | 想法 |
|---|---|---|
| 分層 BFS | O(w) | 每層取最後一個 |
| DFS 先右 | O(h) | 每層第一次到達者 |

左視圖只需把 BFS 改取第一個、或 DFS 改為先左。

## 知識遷移

- **「每層第一個被造訪的節點」技巧**：與 [[0102]] 的 DFS 版相同，用結果陣列長度判斷是否首次到達該深度。
- 底層最左邊的值（LeetCode 513）：同題型，取最後一層第一個。
- 樹的垂直走訪、上視圖：改以「水平座標」分組，同一欄取深度最小者。
- **相關題目**：[[0102]]、[[0104]]。

```python test
s = Solution()
assert s.rightSideView(build_tree([1,2,3,None,5,None,4])) == [1,3,4]
assert s.rightSideView(build_tree([1,2,3,4])) == [1,3,4]
assert s.rightSideView(build_tree([1,None,3])) == [1,3]
assert s.rightSideView(None) == []
assert s.rightSideView(build_tree([1,2,3,4,5,None,None,6])) == [1,3,5,6]
```
