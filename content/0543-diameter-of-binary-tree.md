---
summary: 任何路徑都有唯一的「最高點」；經過節點 v 且以 v 為最高點的最長路徑 = 左高 + 右高。後序遞迴回傳高度，同時在每個節點更新全域答案。
tags: [tree, DFS, postorder, global answer]
---

## 題目本質

二元樹的直徑：任意兩節點間最長路徑的**邊數**。路徑不一定經過根。

- 節點數 `1 ≤ n ≤ 10⁴`
- `[1,2,3,4,5] → 3`（路徑 4→2→1→3 或 5→2→1→3）

## 解法探索

### 用「最高點」分類所有路徑

樹中任一條路徑往上走到某個節點後再往下，這個轉折點是路徑上**深度最淺**的節點，稱為最高點。每條路徑恰有一個最高點。

固定最高點 v，經過 v 的最長路徑 = 「往左子樹走最深」+「往右子樹走最深」：

> [!key]
> 令 `h(None) = 0`、`h(v) = 1 + max(h(v.left), h(v.right))`（以節點數計的高度）。以 v 為最高點的最長路徑，邊數恰為 `h(v.left) + h(v.right)`。
> 直徑 = 所有節點 v 的 `best_through(v)` 最大值。

### 兩個量，一次遞迴

每個節點需要的「左右子樹高度」正是 [[0104]] 遞迴的回傳值。所以一次後序遞迴同時：
- **回傳**：本節點的高度（給父節點用）；
- **副作用**：用 `左高 + 右高` 更新全域直徑。

這是樹題中極常見的模式：**回傳值是「可以往上延伸的資訊」，全域變數記錄「在此處結束的答案」**。兩者不同——路徑在 v 處轉折後就不能再往上延伸，所以 `左高 + 右高` 不能直接回傳。

### 解法一：後序遞迴 + 全域答案（核心解法）

```python solution title="後序 DFS O(n)"
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0

        def height(node):                    # 回傳以節點數計的高度
            nonlocal best
            if not node:
                return 0
            lh, rh = height(node.left), height(node.right)
            best = max(best, lh + rh)        # 以 node 為最高點的最長路徑（邊數）
            return 1 + max(lh, rh)           # 只能選一側往上延伸

        height(root)
        return best
```

時間 O(n)，空間 O(h)。

### 過渡解法：對每個節點重新算高度

對每個節點呼叫一次 `maxDepth(left) + maxDepth(right)`，O(n²)（鏈狀樹時）。瓶頸是高度被重複計算——後序遞迴讓每個子樹的高度只算一次。

### 補充：迭代後序

用堆疊做後序走訪，並以字典 `h[node]` 記錄已算好的高度。避免遞迴深度問題（n = 10⁴ 的鏈狀樹），但程式複雜許多。

```python solution title="迭代後序 + 高度表"
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        h = {None: 0}
        best = 0
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if not node:
                continue
            if done:                         # 子節點都已處理
                lh, rh = h[node.left], h[node.right]
                best = max(best, lh + rh)
                h[node] = 1 + max(lh, rh)
            else:
                stack.append((node, True))
                stack.append((node.right, False))
                stack.append((node.left, False))
        return best
```

## 解法比較

| 解法 | 時間 | 空間 | 備註 |
|---|---|---|---|
| 每節點重算高度 | O(n²) | O(h) | 過渡 |
| 後序遞迴 | O(n) | O(h) | 標準解 |
| 迭代後序 | O(n) | O(n) | 不受遞迴深度限制 |

## 知識遷移

**「回傳值 ≠ 答案」模式**：回傳可以讓父節點繼續使用的「單臂」資訊，在節點處用「雙臂」組合更新全域答案。

- [[0124]]：完全相同的結構，把「高度」換成「單臂最大路徑和」，並處理負數。
- [[0110]]：同樣回傳高度，答案是「是否每個節點左右高度差 ≤ 1」。
- 最長同值路徑（LeetCode 687）：單臂只在值相同時延伸。
- 一般樹（多叉樹）的直徑：取最大的兩個子樹高度相加。無權樹直徑也可以用「兩次 BFS」：從任一點出發找最遠點 u，再從 u 出發找最遠點，距離即直徑。

```python test
s = Solution()
assert s.diameterOfBinaryTree(build_tree([1,2,3,4,5])) == 3
assert s.diameterOfBinaryTree(build_tree([1,2])) == 1
assert s.diameterOfBinaryTree(build_tree([1])) == 0
t = build_tree([1,2,None,3,4,5,None,None,6,7,None,None,8])
assert s.diameterOfBinaryTree(t) == 6
```
