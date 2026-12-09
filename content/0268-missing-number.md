---
summary: 0..n 中恰好缺一個：期望總和 n(n+1)/2 減去實際總和即為答案；或把索引 0..n 與所有值一起 XOR，成對抵銷後剩下缺失的數。
tags: [math, XOR, bit manipulation, cyclic sort]
---

## 題目本質

陣列 `nums` 包含 `[0, n]` 範圍內 n 個**互異**的數，恰好缺少一個。找出缺失的數。進階：O(1) 額外空間、O(n) 時間。

- `1 ≤ n ≤ 10⁴`
- `[3,0,1] → 2`；`[0,1] → 2`；`[9,6,4,2,3,5,7,0,1] → 8`

## 解法探索

### 已知完整集合

我們知道「完整的集合」應該是什麼（0..n），只缺一個。比較「應有」與「實有」的某個**可逆的彙總量**，差值就是缺失的數：

> [!key]
> - **和**：`n(n+1)/2 − sum(nums)`。
> - **XOR**：`(0 ⊕ 1 ⊕ … ⊕ n) ⊕ (nums 的所有元素)`——出現在兩邊的數成對抵銷（[[0136]]），只剩缺失的數。

兩者都只需 O(1) 空間。

### 解法一：數學求和（核心解法）

```python solution title="等差數列和"
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)
```

Python 整數不會溢位。在 C++/Java 中，n 較大時 `n(n+1)/2` 可能溢位，可以改為邊加邊減：`res += i − nums[i]`。

### 解法二：XOR（核心解法）

把索引 `0..n−1` 與 n 本身、以及所有值一起 XOR：

```python solution title="XOR"
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        res = len(nums)                        # 先放入 n
        for i, x in enumerate(nums):
            res ^= i ^ x                       # 索引 i 與值 x 一起 XOR
        return res
```

XOR 沒有溢位問題，是語言無關的最穩健寫法。

### 補充：循環排序 / 原地放置

把每個值 x 放到索引 x 的位置（若 x < n），最後第一個 `nums[i] != i` 的位置就是缺失的數（都對齊則缺的是 n）。O(n) 時間、O(1) 空間，但會修改陣列。這個技巧在「缺失的第一個正數」（LeetCode 41）這類**無法用總和**的題目中是必要的。

```python solution title="原地放置"
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        nums = nums[:]                         # 不修改呼叫端的輸入
        n = len(nums)
        for i in range(n):
            while nums[i] < n and nums[i] != nums[nums[i]]:
                j = nums[i]
                nums[i], nums[j] = nums[j], nums[i]   # 把值放到它的索引位置
        for i in range(n):
            if nums[i] != i:
                return i
        return n
```

## 解法比較

| 解法 | 空間 | 修改輸入 | 限制 |
|---|---|---|---|
| 雜湊集合 | O(n) | 否 | — |
| 排序 | O(1)～O(n) | 是 | O(n log n) |
| 求和 | O(1) | 否 | 其他語言注意溢位 |
| XOR | O(1) | 否 | — |
| 原地放置 | O(1) | 是 | 可推廣到更難的變形 |

## 知識遷移

- **已知全集 → 比較可逆彙總量**：缺一個用和或 XOR；缺兩個（或一缺一重）可以同時用和與平方和、或 XOR 分組（[[0136]] 的 III 版本）。
- **值當索引**：[[0287]]、缺失的第一個正數（LeetCode 41）、找出所有消失的數（LeetCode 448）。
- **相關題目**：[[0136]]、[[0287]]、[[0217]]。

```python test
s = Solution()
assert s.missingNumber([3,0,1]) == 2
assert s.missingNumber([0,1]) == 2
assert s.missingNumber([9,6,4,2,3,5,7,0,1]) == 8
assert s.missingNumber([0]) == 1
assert s.missingNumber([1]) == 0
random.seed(263)
for _ in range(200):
    n = random.randint(1, 20); miss = random.randint(0, n)
    a = [x for x in range(n + 1) if x != miss]; random.shuffle(a)
    assert s.missingNumber(a) == miss
```
