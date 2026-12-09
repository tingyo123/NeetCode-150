---
summary: 逐位彈出最後一位、推入結果；關鍵是在「推入之前」判斷 res·10 + digit 是否會超出 32 位元範圍。Python 要特別處理負數的取餘與整除方向。
tags: [math, overflow, digit manipulation]
---

## 題目本質

反轉 32 位元有號整數 x 的十進位數字。若反轉後超出 `[−2³¹, 2³¹ − 1]`，回傳 0。**假設環境不能儲存 64 位元整數**。

- `123 → 321`；`-123 → -321`；`120 → 21`；`1534236469 → 0`（反轉後 9646324351 溢位）

## 解法探索

### 逐位彈出與推入

- 彈出最後一位：`digit = x % 10`，`x //= 10`；
- 推入結果：`res = res * 10 + digit`。

這與 [[0190]] 的位元反轉是同一個模式，只是基底從 2 變成 10。

### 溢位必須在發生之前檢查

題目要求假設不能儲存 64 位元整數，所以不能先算出 `res * 10 + digit` 再比較——在 C++/Java 中那一步本身就已經溢位了。必須**事先**判斷：

> [!key]
> 對正數：`res * 10 + digit > 2³¹ − 1` ⇔ `res > (2³¹ − 1) // 10`，或 `res == (2³¹ − 1) // 10` 且 `digit > 7`。
> （2³¹ − 1 = 2147483647，最後一位是 7。）負數同理，邊界為 −2147483648，最後一位 8。

### Python 的負數陷阱

Python 的 `//` 向下取整、`%` 的結果與除數同號：`-123 % 10 = 7`、`-123 // 10 = -13`——這與 C 語言的「向零截斷」不同，直接套用會得到錯誤的數字。最簡單的處理是**先取絕對值、記錄符號**，對非負數操作。

### 解法一：符號分離 + 事前檢查溢位（核心解法）

```python solution title="逐位反轉 + 溢位檢查"
class Solution:
    def reverse(self, x: int) -> int:
        INT_MAX = 2**31 - 1                     # 2147483647
        sign = -1 if x < 0 else 1
        x = abs(x)
        limit = INT_MAX if sign > 0 else INT_MAX + 1   # 負數可以到 2147483648
        res = 0
        while x:
            digit = x % 10
            x //= 10
            if res > limit // 10 or (res == limit // 10 and digit > limit % 10):
                return 0                        # 推入前就判斷：不產生溢位的中間值
            res = res * 10 + digit
        return sign * res
```

**實際上會發生 `res == limit // 10` 的邊界嗎？** 輸入本身在 32 位元內，若反轉後的前九位等於 214748364，原數的最高位只能是 1 或 2（輸入最多 10 位、且 ≤ 2147483647），所以最後推入的 digit ≤ 2，不會觸發第二個條件。但寫出完整的檢查是好習慣，也讓函式對任何輸入都正確。

時間 O(log₁₀ |x|)，空間 O(1)。

### 補充：字串反轉

`int(str(abs(x))[::-1]) * sign`，再檢查範圍。在 Python 中最簡潔且完全正確（Python 整數不會溢位），但違反了「不能儲存 64 位元整數」的假設——面試時可以先寫出來，再說明這個限制。

```python solution title="字串反轉（Python 寫法）"
class Solution:
    def reverse(self, x: int) -> int:
        sign = -1 if x < 0 else 1
        r = sign * int(str(abs(x))[::-1])
        return r if -2**31 <= r <= 2**31 - 1 else 0
```

## 知識遷移

- **溢位的事前檢查**：字串轉整數（LeetCode 8，atoi）用完全相同的條件；任何「累積乘以 10 再加上一位數」的過程都要注意。
- **逐位處理**：回文數（LeetCode 9，只反轉一半避免溢位）、[[0202]]（數位平方和）、[[0066]]（逐位加一）。
- **語言差異**：Python 的 `//`、`%` 是向下取整；C/Java 是向零截斷——[[0150]] 的除法也有同樣的問題。
- **相關題目**：[[0190]]（位元反轉）、[[0371]]（32 位元模擬）。

```python test
s = Solution()
assert s.reverse(123) == 321
assert s.reverse(-123) == -321
assert s.reverse(120) == 21
assert s.reverse(0) == 0
assert s.reverse(1534236469) == 0
assert s.reverse(-2147483648) == 0
assert s.reverse(1463847412) == 2147483641
assert s.reverse(-1463847412) == -2147483641
assert s.reverse(1563847412) == 0
```
