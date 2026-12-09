---
summary: 「subRoot 是 root 的子樹」⇔ root 的某個節點與 subRoot 完全相同；暴力是每個節點做一次 Same Tree。更快的做法是序列化後做字串比對，或對子樹做雜湊。
tags: [tree, same tree, serialization, string matching, hashing]
---

## 題目本質

判斷 `subRoot` 是否為 `root` 的子樹：`root` 中存在某個節點，以它為根的**整棵子樹**（包含所有後代）與 `subRoot` 完全相同。

- `root` 節點數 `1 ≤ m ≤ 2000`，`subRoot` 節點數 `1 ≤ n ≤ 1000`
- `root=[3,4,5,1,2], subRoot=[4,1,2] → True`
- `root=[3,4,5,1,2,null,null,null,null,0], subRoot=[4,1,2] → False`（4 的子樹多了一個 0）

## 解法探索

### 直接組合已知的工具

「某個節點的子樹與 subRoot 相同」＝ 對 root 的每個節點呼叫 [[0100]]。最壞 O(m·n)，在本題範圍（2000 × 1000）內完全可行。

要更快，需要讓「比較兩棵樹是否相同」變成 O(1)，或把整個問題轉成已知的高效問題：

- **序列化 + 字串比對**：把樹轉成字串，「子樹」就變成「子字串」——但必須設計序列化讓兩者等價。
- **子樹雜湊（Merkle hash）**：為每棵子樹計算雜湊值，比較雜湊值。

### 解法一：每個節點做 Same Tree（核心解法）

```python solution title="遞迴 O(m·n)"
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def same(a, b):
            if not a and not b:
                return True
            if not a or not b or a.val != b.val:
                return False
            return same(a.left, b.left) and same(a.right, b.right)

        if not root:
            return False                       # subRoot 非空（題目保證）
        return same(root, subRoot) or self.isSubtree(root.left, subRoot) or self.isSubtree(root.right, subRoot)
```

實務上 `same` 通常在前幾層就因值不同而失敗，平均遠快於 O(m·n)。

### 解法二：序列化 + 子字串比對（核心解法：線性時間）

#### 讓「子樹」等價於「子字串」的條件

1. **必須記錄空節點**：否則不同結構可能有相同序列（[[0100]] 的補充說明）。
2. **每個值前後要有分隔符**：否則 `root` 中值 `12` 的序列 `,12` 會包含 subRoot 中值 `2` 的序列 `2`。在每個值前加上分隔符（如 `^`），並在每個值後也以分隔符結束，比對時就只能從值的開頭對齊。

用前序：`ser(v) = "^" + str(v.val) + ser(left) + ser(right)`，空節點為 `"#"`。由於前序序列中一棵子樹對應一段**連續**且自成一體的區段，加上分隔符後：subRoot 的序列是 root 序列的子字串 ⇔ subRoot 是 root 的子樹。

```python solution title="序列化 + 子字串搜尋"
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def ser(node, out):
            if not node:
                out.append("#")
                return
            out.append("^" + str(node.val))
            ser(node.left, out)
            ser(node.right, out)

        a, b = [], []
        ser(root, a)
        ser(subRoot, b)
        return ",".join(b) in ",".join(a)
```

**分隔符的必要性**：以 `","` join 後，每個 token 都以 `^`（值）或 `#`（空）開頭，比對字串 `"^2,#,#"` 無法從 `"^12,#,#"` 的中間開始匹配（`"^12"` 中 `2` 前面是 `1` 不是 `^`）。

**複雜度**：序列化 O(m + n)。Python 的 `in` 在實作上接近線性（CPython 使用混合式的 two-way / Boyer–Moore 演算法），理論上要保證 O(m+n) 則使用 KMP。空間 O(m + n)。

### 補充：子樹雜湊

後序計算每棵子樹的雜湊：`H(v) = hash((v.val, H(left), H(right)))`。若 `H(某節點) == H(subRoot)`，再用 `same` 確認（避免雜湊碰撞）。O(m + n) 期望時間。這是「**Merkle 樹**」的思想——Git 與區塊鏈用來快速比較兩棵樹的內容。

```python solution title="子樹雜湊（含碰撞確認）"
class Solution:
    def isSubtree(self, root: Optional[TreeNode], subRoot: Optional[TreeNode]) -> bool:
        def same(a, b):
            if not a or not b:
                return a is b
            return a.val == b.val and same(a.left, b.left) and same(a.right, b.right)

        def h(node, record):
            if not node:
                return hash("#")
            v = hash((node.val, h(node.left, record), h(node.right, record)))
            if record is not None:
                record.append((v, node))
            return v

        target = h(subRoot, None)
        nodes = []
        h(root, nodes)
        return any(v == target and same(node, subRoot) for v, node in nodes)
```

## 解法比較

| 解法 | 時間 | 空間 | 備註 |
|---|---|---|---|
| 逐節點 Same Tree | O(m·n) 最壞 | O(h) | 最直觀，題目範圍內足夠 |
| 序列化 + 字串比對 | O(m+n)（用 KMP） | O(m+n) | 需小心分隔符與空節點 |
| 子樹雜湊 | 期望 O(m+n) | O(m) | 可推廣到「找所有重複子樹」 |

## 知識遷移

- **把結構問題轉成序列問題**：樹 → 序列化字串，子樹 → 子字串。關鍵是序列化必須**單射且保留包含關係**。
- 尋找重複子樹（LeetCode 652）：為每棵子樹序列化或雜湊，用雜湊表計數。
- **相關題目**：[[0100]]、[[0297]]（序列化設計）、[[0271]]（分隔與單射）。

```python test
s = Solution()
assert s.isSubtree(build_tree([3,4,5,1,2]), build_tree([4,1,2])) is True
assert s.isSubtree(build_tree([3,4,5,1,2,None,None,None,None,0]), build_tree([4,1,2])) is False
assert s.isSubtree(build_tree([12]), build_tree([2])) is False
assert s.isSubtree(build_tree([1,1]), build_tree([1])) is True
assert s.isSubtree(build_tree([2,None,12]), build_tree([2])) is False
assert s.isSubtree(build_tree([3,4,5,1,None,2]), build_tree([3,1,2])) is False
```
