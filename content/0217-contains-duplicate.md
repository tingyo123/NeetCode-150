---
summary: 「是否有重複」等價於「掃描時是否遇到見過的值」；雜湊集合把每次查詢降到 O(1)，排序則讓重複值相鄰。
tags: [hash set, sorting]
---

## 題目本質

給定整數陣列 `nums`，若任一值出現至少兩次回傳 `True`，否則 `False`。

- `1 ≤ n ≤ 10⁵`，`-10⁹ ≤ nums[i] ≤ 10⁹`
- `[1,2,3,1] → True`；`[1,2,3,4] → False`

值域高達 ±10⁹，無法開「值 → 計數」的陣列；n 到 10⁵，O(n²) 兩兩比較約 5×10⁹ 次，不可行。

## 解法探索

### 瓶頸：「這個值之前出現過嗎？」

兩兩比較的內層迴圈，本質上是在問「`nums[j]` 是否等於某個更早的元素」。要讓這個問題變快，有兩條路：

1. **讓查詢變快**：把見過的值放進雜湊集合，查詢 O(1)。
2. **讓相等的值聚在一起**：排序後，重複值必然相鄰，只需比較鄰居。

### 解法一：雜湊集合（核心解法）

#### 核心原理

不變量：處理 `nums[j]` 前，`seen` 恰為 `nums[0..j-1]` 的值集合。若 `nums[j] ∈ seen`，就找到重複；掃完都沒命中，代表所有值互異。可以**提早結束**——第一次撞到重複就回傳。

```python solution title="雜湊集合 + 提早結束"
class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        seen = set()
        for x in nums:
            if x in seen:
                return True
            seen.add(x)
        return False
```

一行版本 `return len(set(nums)) < len(nums)` 也正確，差別在於它一定會建完整個集合，無法提早結束；在重複出現得很早的輸入上較慢，但寫法最簡潔。

#### 複雜度

時間 O(n)（平均每次集合操作 O(1)），空間 O(n)。

### 解法二：排序後比較相鄰（補充解法）

排序把「全域找相等」化為「局部比較鄰居」：若 `a == b` 且排序後兩者之間沒有其他值能插入，它們必定相鄰。

```python solution title="排序 + 相鄰比較"
class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        nums = sorted(nums)              # 不修改呼叫端的輸入
        for i in range(1, len(nums)):
            if nums[i] == nums[i - 1]:
                return True
        return False
```

時間 O(n log n)；空間取決於排序：`sorted` 需 O(n)，若允許原地 `nums.sort()` 則額外空間為 Timsort 的 O(n) 最壞情況（其他語言的堆積排序可做到 O(1)）。當**記憶體受限**時，這是用時間換空間的選項。

## 解法比較

| 解法 | 時間 | 額外空間 | 提早結束 | 適用 |
|---|---|---|---|---|
| 雜湊集合 | O(n) | O(n) | 可 | 預設首選 |
| 排序 | O(n log n) | O(1)～O(n) | 排序後才可 | 記憶體受限、或之後還需要有序資料 |

## 知識遷移

- **存在性查詢 → 雜湊集合**：凡是「是否見過 X」的問題，第一反應是 `set`。[[0001]] 是它的進階版（值 → 索引的 `dict`）。
- **排序讓相等元素相鄰**：這個性質是 [[0015]]、[[0090]]、[[0040]] 中「去重」技巧的基礎——排序後跳過與前一個相同的元素。
- **變形**：
  - 「距離不超過 k 的重複」（LeetCode 219）→ 集合只保留最近 k 個元素，也就是**滑動視窗 + 集合**。
  - 「值差 ≤ t 且距離 ≤ k」（LeetCode 220）→ 雜湊無法查「接近」，改用桶（bucket）或有序結構。
  - 值域小且已知（如 `1..n`）→ 可用陣列計數或原地標記，見 [[0287]]。

```python test
s = Solution()
assert s.containsDuplicate([1,2,3,1]) is True
assert s.containsDuplicate([1,2,3,4]) is False
assert s.containsDuplicate([1,1,1,3,3,4,3,2,4,2]) is True
assert s.containsDuplicate([7]) is False
assert s.containsDuplicate([-1000000000, 1000000000]) is False
a = [5, 3, 1]
s.containsDuplicate(a)
assert a == [5, 3, 1]
```
