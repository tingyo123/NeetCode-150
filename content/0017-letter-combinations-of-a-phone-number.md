---
summary: 每個數字是一層、每個字母是一個分支——答案是各數字字母集合的笛卡兒積；回溯、迭代擴充、itertools.product 是同一件事的三種寫法。
tags: [backtracking, cartesian product]
---

## 題目本質

數字 2–9 對應電話按鍵上的字母（2: abc、3: def、…、7: pqrs、9: wxyz），給定數字字串 `digits`，回傳所有可能的字母組合。

- `0 ≤ len(digits) ≤ 4`
- `"23" → ["ad","ae","af","bd","be","bf","cd","ce","cf"]`；`"" → []`

## 解法探索

### 這是笛卡兒積

第 i 個位置的字母必須取自 `digits[i]` 對應的集合，各位置獨立。所有組合就是這些集合的**笛卡兒積**，數量為各集合大小的乘積（最多 4⁴ = 256）。

> [!key]
> 決策樹的第 i 層對應第 i 個數字，分支數為該數字的字母數。與 [[0046]]、[[0078]] 不同，這裡**各層的選擇互不影響**，不需要 used 或 start，也沒有剪枝。

### 唯一的陷阱：空輸入

`digits = ""` 時應回傳 `[]`，而不是 `[""]`。直覺上「零個集合的笛卡兒積」是一個空元組，但題目定義為空串列，需要特判。

### 解法一：回溯（核心解法）

```python solution title="回溯"
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        res, path = [], []

        def dfs(i):
            if i == len(digits):
                res.append("".join(path))
                return
            for ch in keys[digits[i]]:
                path.append(ch)
                dfs(i + 1)
                path.pop()

        dfs(0)
        return res
```

### 解法二：迭代擴充（補充解法）

```python solution title="逐位擴充"
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []
        keys = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        res = [""]
        for d in digits:
            res = [prefix + ch for prefix in res for ch in keys[d]]
        return res
```

這也是 BFS 的視角：每處理一個數字，就把「上一層的所有節點」展開一層。Python 標準庫的 `itertools.product(*(keys[d] for d in digits))` 做的是同一件事。

### 複雜度

設 n = len(digits)，輸出最多 4ⁿ 個字串，每個長度 n：O(n · 4ⁿ) 時間；回溯版額外空間 O(n)。

## 知識遷移

- **笛卡兒積型回溯**：各層獨立、無約束。一旦加入約束（字母不能重複、和為目標等），就變成需要剪枝的回溯。
- **對照表**：[[0078]]（每層二選一）、[[0046]]（每層選未使用者）、本題（每層從固定集合選）、[[0051]]（每層選不衝突的位置）——回溯題的差異主要在「每層的選擇集合如何定義」。
- 擴展：字母大小寫全排列（LeetCode 784）、生成所有長度為 n 的二進位字串等。

```python test
s = Solution()
assert sorted(s.letterCombinations("23")) == ["ad","ae","af","bd","be","bf","cd","ce","cf"]
assert s.letterCombinations("") == []
assert sorted(s.letterCombinations("2")) == ["a","b","c"]
assert len(s.letterCombinations("79")) == 16
assert len(s.letterCombinations("2379")) == 3 * 3 * 4 * 4
```
