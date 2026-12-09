---
summary: XOR 滿足交換律、結合律，且 x ⊕ x = 0、x ⊕ 0 = x；把所有數 XOR 起來，成對的數互相抵銷，剩下的就是只出現一次的數。O(n) 時間、O(1) 空間。
tags: [bit manipulation, XOR]
---

## 題目本質

非空整數陣列中，除了一個元素只出現一次，其餘每個元素都**恰好出現兩次**。找出那個只出現一次的元素。要求線性時間、常數額外空間。

- `1 ≤ n ≤ 3×10⁴`，`-3×10⁴ ≤ nums[i] ≤ 3×10⁴`
- `[2,2,1] → 1`；`[4,1,2,1,2] → 4`

## 解法探索

### 常規工具都需要空間

- 雜湊集合：見過就移除、沒見過就加入，最後剩一個——O(n) 空間。
- 排序後檢查相鄰：O(n log n)。
- `2 × sum(set(nums)) − sum(nums)`：利用「每個數出現兩次」的結構，但集合仍需 O(n) 空間。

要做到 O(1) 空間，需要一個能「讓成對元素自動消失」的運算。

### XOR 的三個性質

> [!key]
> 1. `x ⊕ x = 0`（相同的數抵銷）
> 2. `x ⊕ 0 = x`
> 3. 交換律與結合律（順序無關）
>
> 所以 `a ⊕ b ⊕ a ⊕ c ⊕ b = (a ⊕ a) ⊕ (b ⊕ b) ⊕ c = 0 ⊕ 0 ⊕ c = c`。

XOR 可以想成「逐位元的不進位加法（mod 2）」：每個位元上，出現偶數次的 1 會互相抵銷。

### 解法一：全部 XOR（核心解法）

```python solution title="XOR O(n) / O(1)"
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        res = 0
        for x in nums:
            res ^= x
        return res
```

也可以寫成 `functools.reduce(operator.xor, nums)`。負數在 Python 中以無限長的二補數表示，XOR 結果仍然正確。

### 補充：雜湊集合

```python solution title="雜湊集合 O(n) 空間"
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        seen = set()
        for x in nums:
            if x in seen:
                seen.remove(x)
            else:
                seen.add(x)
        return seen.pop()
```

思路直觀，但不符合常數空間要求。注意它其實就是在模擬 XOR：集合的「加入/移除」切換，等同於每個值的出現次數 mod 2。

## 知識遷移

**XOR 技巧家族**：

- [[0268]]：缺失數字——把 `0..n` 與陣列一起 XOR，成對抵銷後剩下缺的那個。
- 單一數字 II（LeetCode 137，其他數出現三次）：逐位元統計 1 的個數 mod 3；或用兩個變數模擬三進位狀態機。
- 單一數字 III（LeetCode 260，兩個數只出現一次）：全部 XOR 得到 `a ⊕ b`，取其任一為 1 的位元（`x & −x`）把陣列分成兩組，每組各做一次本題。
- [[0287]]：限制更嚴格的「找重複」，XOR 不直接適用（重複次數不固定）。
- **XOR 前綴**：子陣列 XOR 查詢（LeetCode 1310），`xor(l..r) = P[r+1] ⊕ P[l]`——與前綴和相同的結構，因為 XOR 是自己的逆運算。

```python test
s = Solution()
assert s.singleNumber([2,2,1]) == 1
assert s.singleNumber([4,1,2,1,2]) == 4
assert s.singleNumber([1]) == 1
assert s.singleNumber([-3,7,7]) == -3
assert s.singleNumber([0,-1,-1]) == 0
```
