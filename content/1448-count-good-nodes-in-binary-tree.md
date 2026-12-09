---
summary: 「好節點」只依賴根到它這條路徑上的最大值——由上而下傳遞「目前路徑最大值」，每個節點 O(1) 判斷。
tags: [tree, DFS, top-down state]
---

## 題目本質

若從根到節點 X 的路徑上，**沒有任何節點的值大於 X**，則 X 是「好節點」。回傳好節點的數量。

- 節點數 `1 ≤ n ≤ 10⁵`，`-10⁴ ≤ val ≤ 10⁴`
- `[3,1,4,3,null,1,5] → 4`（根 3、左下的 3、4、5）
- 根節點一定是好節點。

## 解法探索

### 需要什麼資訊

判斷 X 是否為好節點，只需要一個數字：**路徑上（不含 X）的最大值** `m`。X 是好節點 ⇔ `X.val ≥ m`。

這個資訊來自祖先，屬於**由上而下**傳遞的狀態（對照 [[0104]] 中由下而上回傳高度）：

> [!key]
> DFS 時把「到目前為止的路徑最大值」當參數往下傳；到達子節點前更新 `m = max(m, node.val)`。

每個節點的判斷 O(1)，不需回頭查看祖先。

### 解法一：遞迴 DFS（核心解法）

```python solution title="DFS 傳遞路徑最大值"
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        def dfs(node, path_max):
            if not node:
                return 0
            good = 1 if node.val >= path_max else 0
            path_max = max(path_max, node.val)
            return good + dfs(node.left, path_max) + dfs(node.right, path_max)

        return dfs(root, root.val)
```

`path_max` 是**值參數**，各分支獨立——左子樹更新的最大值不會影響右子樹。這正是遞迴參數的優點：狀態的「回溯」是自動的。

時間 O(n)，空間 O(h)。

### 解法二：迭代 DFS / BFS（補充解法）

堆疊或佇列中放 `(node, path_max)`，邏輯相同。n = 10⁵ 的鏈狀樹會讓遞迴深度過大，迭代版更穩。

```python solution title="迭代 (node, path_max)"
class Solution:
    def goodNodes(self, root: TreeNode) -> int:
        count = 0
        stack = [(root, root.val)]
        while stack:
            node, m = stack.pop()
            if node.val >= m:
                count += 1
            m = max(m, node.val)
            if node.left:
                stack.append((node.left, m))
            if node.right:
                stack.append((node.right, m))
        return count
```

## 知識遷移

**由上而下傳遞路徑狀態**：任何「判斷依賴於根到此節點的整條路徑」的問題。

- [[0098]]：傳遞合法的值域上下界。
- 路徑總和（LeetCode 112/113）：傳遞累積和。
- 根到葉數字之和（LeetCode 129）：傳遞 `cur * 10 + val`。
- 二元樹中的最長連續序列、路徑上的最大差值（LeetCode 1026：傳遞路徑最大與最小值）。

**與由下而上的對比**：由上而下傳的是「祖先給的資訊」，由下而上回傳的是「子樹算出的資訊」。[[0124]] 則同時需要兩者的思考。

```python test
s = Solution()
assert s.goodNodes(build_tree([3,1,4,3,None,1,5])) == 4
assert s.goodNodes(build_tree([3,3,None,4,2])) == 3
assert s.goodNodes(build_tree([1])) == 1
assert s.goodNodes(build_tree([2,None,4,10,8,None,None,4])) == 4
assert s.goodNodes(build_tree([-1,-2,-3])) == 1
```
