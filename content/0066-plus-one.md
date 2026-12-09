---
summary: 從最低位往前加一：遇到 9 變 0 並繼續進位，遇到非 9 加一後立即結束；若全部都是 9，結果是 1 後面接 n 個 0。
tags: [math, carry, array]
---

## 題目本質

非負整數以陣列 `digits` 表示（最高位在前、無前導零，除非數字本身是 0），回傳該數加一後的陣列。

- `1 ≤ len(digits) ≤ 100`
- `[1,2,3] → [1,2,4]`；`[4,3,2,1] → [4,3,2,2]`；`[9] → [1,0]`；`[9,9,9] → [1,0,0,0]`

## 解法探索

### 進位只會沿著連續的 9 傳遞

加一的過程就是直式加法的特例：

- 最低位若不是 9，直接加一，**完全不會進位**，結束。
- 若是 9，變成 0，進位給前一位，前一位重複同樣的判斷。

> [!key]
> 進位只會穿過**尾端連續的 9**。從右往左，把遇到的 9 都改成 0，遇到第一個非 9 就加一並回傳。如果迴圈走完都沒有遇到非 9（全是 9），答案是 `[1] + [0] * n`。

不需要轉成整數（100 位數在多數語言中會溢位；Python 雖然可以，但違背題目用意）。

### 解法一：從尾端進位（核心解法）

```python solution title="逐位進位 O(n)"
class Solution:
    def plusOne(self, digits: List[int]) -> List[int]:
        digits = digits[:]                       # 不修改呼叫端的輸入
        for i in range(len(digits) - 1, -1, -1):
            if digits[i] < 9:
                digits[i] += 1
                return digits                    # 沒有進位了，立刻結束
            digits[i] = 0                        # 9 + 1 = 10：寫 0，繼續進位
        return [1] + digits                      # 全部都是 9
```

**全為 9 時的結果**：所有位都已被改成 0，只需在前面補 1。

時間 O(n)（最壞情況全為 9），平均情況 O(1)（最低位是 9 的機率只有 1/10）。空間 O(1)（不計輸出）。

### 補充：一般化的進位加法

把「加一」視為「加上一個 carry」：`carry = 1`，從右往左 `total = digits[i] + carry`、`digits[i] = total % 10`、`carry = total // 10`，最後若 carry 仍為 1 就在前面補上。這個形式可以直接推廣到「加上任意一個整數」（LeetCode 989）或兩個字串相加（LeetCode 415）。

```python solution title="通用進位迴圈"
class Solution:
    def plusOne(self, digits: List[int]) -> List[int]:
        res = digits[:]
        carry = 1
        for i in range(len(res) - 1, -1, -1):
            carry, res[i] = divmod(res[i] + carry, 10)
            if carry == 0:
                break
        return [carry] + res if carry else res
```

## 知識遷移

- **大數運算家族**：[[0002]]（鏈結串列逐位相加）、[[0043]]（字串相乘）、[[0371]]（位元層級的進位）。
- **提早結束**：進位一旦停止，更高位都不會改變——這讓平均複雜度遠低於最壞情況。
- 二進位計數器的攤銷分析：反覆加一時，每次平均翻轉的位元數是 O(1)——本題的「只有尾端連續 9 會改變」就是十進位版本。

```python test
s = Solution()
assert s.plusOne([1,2,3]) == [1,2,4]
assert s.plusOne([4,3,2,1]) == [4,3,2,2]
assert s.plusOne([9]) == [1,0]
assert s.plusOne([9,9,9]) == [1,0,0,0]
assert s.plusOne([0]) == [1]
assert s.plusOne([1,9,9]) == [2,0,0]
for x in range(0, 1200):
    d = [int(c) for c in str(x)]
    assert s.plusOne(d) == [int(c) for c in str(x + 1)]
```
