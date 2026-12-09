---
summary: BFS 佇列天然按層出隊；每輪先記下目前佇列長度（＝本層節點數），只彈出這麼多個，就能把層與層切開。
tags: [tree, BFS, level order]
---

## 題目本質

回傳二元樹的層序走訪結果：由上到下、每層由左到右，**每層一個串列**。

- 節點數 `0 ≤ n ≤ 2000`
- `[3,9,20,null,null,15,7] → [[3],[9,20],[15,7]]`；`[] → []`

## 解法探索

### 為什麼是 BFS

DFS 會先一路往下鑽，同一層的節點分散在不同時間被造訪。BFS 用佇列「先進先出」：第 d 層的節點全部出隊之前，第 d+1 層的節點只會被加到佇列尾端——所以**佇列中永遠是「第 d 層的剩餘部分 + 第 d+1 層的已發現部分」**。

### 如何切開層

> [!key]
> 每一輪開始時，佇列中**恰好**是完整的一層。先記下 `len(q)`，只處理這麼多個節點；它們的孩子會排在後面，成為下一輪的完整一層。

### 解法一：分層 BFS（核心解法）

```python solution title="BFS O(n)"
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if not root:
            return []
        res, q = [], deque([root])
        while q:
            level = []
            for _ in range(len(q)):          # len(q) 在迴圈開始時就固定
                node = q.popleft()
                level.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            res.append(level)
        return res
```

`range(len(q))` 只在進入 for 時求值一次，迴圈內 append 不會影響次數——這正是需要的行為。

時間 O(n)，空間 O(w)（w 為最大層寬，完全二元樹最後一層約 n/2）。

### 解法二：DFS 攜帶深度（補充解法）

DFS 時傳入深度 d，把節點值加到 `res[d]`。前序且先左後右，保證每層內是由左到右的順序。

```python solution title="DFS + 深度索引"
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        res = []

        def dfs(node, d):
            if not node:
                return
            if d == len(res):                # 第一次到達這一層
                res.append([])
            res[d].append(node.val)
            dfs(node.left, d + 1)
            dfs(node.right, d + 1)

        dfs(root, 0)
        return res
```

空間 O(h)。說明「層序」不一定非用 BFS：只要能知道每個節點的深度，且同層內的造訪順序正確。

## 解法比較

| 解法 | 空間 | 適用 |
|---|---|---|
| 分層 BFS | O(w) | 層相關問題的通用解；可提早終止（如找最淺的葉） |
| DFS + 深度 | O(h) | 寬樹時更省空間；需要確保同層順序 |

## 知識遷移

**分層 BFS 模板**是大量題目的骨架：

- [[0199]]：每層取最後一個。
- 鋸齒形層序（LeetCode 103）：奇數層反轉。
- 每層平均值、每層最大值（LeetCode 637、515）。
- 最小深度（LeetCode 111）：第一個葉節點所在層。
- **圖上的 BFS 分層**：[[0994]]（每一層 = 一分鐘）、[[0127]]（每一層 = 一次變換）、[[0286]]（多源 BFS）。在圖上需要額外的 visited 集合，樹則不需要（沒有環）。

```python test
s = Solution()
assert s.levelOrder(build_tree([3,9,20,None,None,15,7])) == [[3],[9,20],[15,7]]
assert s.levelOrder(build_tree([1])) == [[1]]
assert s.levelOrder(None) == []
assert s.levelOrder(build_tree([1,2,3,4,None,None,5])) == [[1],[2,3],[4,5]]
```
