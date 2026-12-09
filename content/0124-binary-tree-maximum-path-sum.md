---
summary: 每條路徑有唯一最高點；以 v 為最高點的最佳路徑 = v + max(0, 左單臂) + max(0, 右單臂)。遞迴回傳「單臂」（只能選一側往上延伸），全域記錄「雙臂」答案；負貢獻直接捨棄。
tags: [tree, DFS, postorder, tree DP, global answer]
---

## 題目本質

路徑是樹中一串相鄰節點的序列，每個節點最多出現一次，**不一定經過根**、至少包含一個節點。求所有路徑中節點值總和的最大值。

- 節點數 `1 ≤ n ≤ 3×10⁴`，`-1000 ≤ val ≤ 1000`
- `[1,2,3] → 6`（2→1→3）；`[-10,9,20,null,null,15,7] → 42`（15→20→7）；`[-3] → -3`

## 解法探索

### 延續 [[0543]] 的結構

直徑問題中，每條路徑都有唯一的最高點，經過最高點 v 的路徑 = 往左延伸的一臂 + v + 往右延伸的一臂。本題把「長度」換成「權重和」，結構完全相同，差別只有兩點：

1. **權重可能為負**：一臂的總和若為負，不如不要那一臂（路徑只取 v 本身也合法）。
2. 答案至少包含一個節點，所以全為負時答案是最大的那個負數，不是 0。

### 定義兩個量

- `gain(v)`：從 v 出發、**只往下走一側**（或不走）的最大路徑和——這是能「接到父節點上」的資訊，因為路徑經過父節點後，在 v 處不能再分岔。
  `gain(v) = v.val + max(0, gain(left), gain(right))`
- `through(v)`：以 v 為最高點的最佳路徑和——這是「在 v 處結束轉折」的答案，不能往上傳。
  `through(v) = v.val + max(0, gain(left)) + max(0, gain(right))`

> [!key]
> 遞迴**回傳** `gain`（單臂），同時用 `through`（雙臂）更新全域最大值。回傳值與答案不同，是樹形 DP 最常見的陷阱。

### 解法一：後序 DFS（核心解法）

```python solution title="後序 DFS O(n)"
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = root.val                              # 至少包含一個節點

        def gain(node):
            nonlocal best
            if not node:
                return 0
            left = max(gain(node.left), 0)           # 負的一臂直接捨棄
            right = max(gain(node.right), 0)
            best = max(best, node.val + left + right)    # 雙臂：以 node 為最高點
            return node.val + max(left, right)           # 單臂：可往上延伸

        gain(root)
        return best
```

**為什麼初始化 `best = root.val` 而不是 0？** 全為負數時（如 `[-3]`），答案是 −3。任何單一節點都是合法路徑，而 `through(v) ≥ v.val`，所以全域最大值至少是某個節點值；以 `root.val` 或 `-inf` 初始化皆可，0 則錯誤。

**`gain` 回傳值可能為負**：例如葉節點 −5 回傳 −5，但父節點會用 `max(…, 0)` 把它截掉。回傳原值（而不是在回傳前截斷）讓語意更清楚：`gain` 是「必須包含 node」的單臂最大值。

#### Dry Run（`[-10,9,20,null,null,15,7]`）

| 節點 | 左臂 | 右臂 | through | 回傳 gain |
|---|---|---|---|---|
| 9 | 0 | 0 | 9 | 9 |
| 15 | 0 | 0 | 15 | 15 |
| 7 | 0 | 0 | 7 | 7 |
| 20 | 15 | 7 | **42** | 35 |
| −10 | 9 | 35 | 34 | 25 |

#### 複雜度

時間 O(n)，空間 O(h)。

### 過渡思路：枚舉最高點並重算

對每個節點各自計算左右兩側的最大單臂，O(n²)。瓶頸與 [[0543]] 相同——子樹資訊被重複計算，後序遞迴讓每個子樹只算一次。

## 知識遷移

**樹形 DP 的「單臂 / 雙臂」模式**

```python title="單臂回傳、雙臂更新"
def dfs(node):
    if not node: return BASE
    L, R = dfs(node.left), dfs(node.right)
    answer = combine_both(node, L, R)      # 在此轉折的答案
    return extend_one(node, L, R)          # 可往上延伸的資訊
```

- [[0543]]：權重為 1、不需處理負數的版本。
- 最長同值路徑（LeetCode 687）：單臂只在孩子值相同時延伸。
- 一般圖上的「最大路徑和」是 NP-hard 的最長路徑問題；樹沒有環，才能用這種線性 DP。
- **一維版本**：[[0053]] 最大子陣列和——`cur = max(x, cur + x)` 正是「負的前綴直接捨棄」，與本題的 `max(gain, 0)` 同一思想。

```python test
s = Solution()
assert s.maxPathSum(build_tree([1,2,3])) == 6
assert s.maxPathSum(build_tree([-10,9,20,None,None,15,7])) == 42
assert s.maxPathSum(build_tree([-3])) == -3
assert s.maxPathSum(build_tree([2,-1])) == 2
assert s.maxPathSum(build_tree([-2,-1])) == -1
assert s.maxPathSum(build_tree([5,4,8,11,None,13,4,7,2,None,None,None,1])) == 48
assert s.maxPathSum(build_tree([1,-2,3])) == 4
```
