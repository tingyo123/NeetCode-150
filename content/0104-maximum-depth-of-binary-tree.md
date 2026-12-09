---
summary: 深度 = 1 + max(左子樹深度, 右子樹深度)，空樹深度 0；也可以用 BFS 數有幾層，或用堆疊攜帶 (節點, 深度) 做迭代 DFS。
tags: [tree, DFS, BFS, recursion]
---

## 題目本質

回傳二元樹的最大深度：從根到最遠葉節點的路徑上的**節點數**。

- 節點數 `0 ≤ n ≤ 10⁴`
- `[3,9,20,null,null,15,7] → 3`；`[1,null,2] → 2`；`[] → 0`

## 解法探索

### 兩種看待「深度」的方式

1. **由下而上（後序）**：子樹的深度已知時，整棵樹的深度 = `1 + max(左, 右)`。這是「讓子問題回傳資訊」的遞迴。
2. **由上而下（前序）/逐層**：從根出發攜帶目前深度往下走，到達每個節點時更新全域最大值；或者用 BFS 一層一層走，數總共幾層。

兩者都是 O(n)，但思維方向不同，後續題目會分別用到。

### 解法一：遞迴（由下而上，核心解法）

```python solution title="遞迴 O(n)"
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))
```

**正確性**：對樹高歸納。空樹深度 0；非空樹的最深路徑必經過根，接著進入左或右子樹中較深者。

時間 O(n)，空間 O(h)。n = 10⁴ 且樹退化為鏈時，遞迴深度 10⁴ 超過 Python 預設上限 1000——LeetCode 有調高上限，但一般環境中迭代版更安全。

### 解法二：BFS 逐層計數（核心解法）

```python solution title="BFS 層數"
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if not root:
            return 0
        q, depth = deque([root]), 0
        while q:
            depth += 1
            for _ in range(len(q)):          # 一次處理完整的一層
                node = q.popleft()
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
        return depth
```

`for _ in range(len(q))` 先固定本層的節點數，是「**分層 BFS**」的標準寫法，[[0102]] 會反覆使用。

### 解法三：迭代 DFS 攜帶深度（補充解法）

```python solution title="堆疊 (node, depth)"
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        stack = [(root, 1)] if root else []
        best = 0
        while stack:
            node, d = stack.pop()
            best = max(best, d)
            for child in (node.left, node.right):
                if child:
                    stack.append((child, d + 1))
        return best
```

由上而下傳遞狀態：每個節點的「深度」由父節點給定。

## 解法比較

| 解法 | 資訊流向 | 空間 | 適合延伸到 |
|---|---|---|---|
| 遞迴後序 | 子 → 父 | O(h) | 需要合併子樹結果的題目 |
| BFS 分層 | 逐層 | O(w) | 與「層」相關的題目 |
| 迭代 DFS | 父 → 子 | O(h) | 路徑上需攜帶狀態的題目 |

## 知識遷移

- **由下而上**：[[0543]]（直徑在每個節點用左右深度合成）、[[0110]]（平衡判斷）、[[0124]]（最大路徑和）。
- **由上而下攜帶狀態**：[[1448]]（攜帶路徑上的最大值）、[[0098]]（攜帶合法範圍）。
- **BFS 分層**：[[0102]]、[[0199]]。最小深度（LeetCode 111）用 BFS 更自然——遇到第一個葉節點即可停止；遞迴版要小心「只有一側子樹」時不能取 min(0, …)。

```python test
s = Solution()
assert s.maxDepth(build_tree([3,9,20,None,None,15,7])) == 3
assert s.maxDepth(build_tree([1,None,2])) == 2
assert s.maxDepth(None) == 0
assert s.maxDepth(build_tree([0])) == 1
assert s.maxDepth(build_tree([1,2,None,3,None,4])) == 4
```
