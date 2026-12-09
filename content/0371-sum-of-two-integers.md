---
summary: 加法 = 不進位的和（a ⊕ b）+ 進位（(a & b) << 1）；反覆把兩者再相加直到進位為 0。Python 整數無固定寬度，必須用 32 位元遮罩模擬溢位並把結果轉回有號數。
tags: [bit manipulation, XOR, carry, two's complement]
---

## 題目本質

不使用 `+` 與 `-` 運算子，計算兩個整數 a、b 的和。

- `-1000 ≤ a, b ≤ 1000`
- `a=1, b=2 → 3`；`a=2, b=3 → 5`；`a=-1, b=1 → 0`

## 解法探索

### 把加法拆成兩部分

逐位元相加時，每一位有兩個輸出：**本位和**與**進位**。

| a 的位 | b 的位 | 本位和 | 進位 |
|---|---|---|---|
| 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 1 |

本位和正好是 XOR，進位正好是 AND（進位要加到高一位，所以左移一位）：

> [!key]
> `a + b = (a ⊕ b) + ((a & b) << 1)`
> 右邊仍是加法，但可以重複套用：令 `a = a ⊕ b`、`b = (a & b) << 1`，直到 `b == 0`（沒有進位）時，`a` 就是答案。

每一輪，進位最低的 1 至少往左移一位，所以在固定寬度下最多 32 輪就結束。

### Python 的陷阱：無限寬度

在 C/Java 中，32 位元整數會自然溢位，負數的進位最終會被「推出去」。但 Python 的整數是無限精度的二補數：`-1` 的二進位是無限多個 1，進位會**無限地往左移**，迴圈永不終止。

解法：用遮罩 `0xFFFFFFFF` 把每一步限制在 32 位元內，模擬固定寬度；最後若結果的第 31 位為 1（代表負數），轉回 Python 的負整數：`~(a ^ 0xFFFFFFFF)`。

### 解法一：迭代 + 32 位元遮罩（核心解法）

```python solution title="XOR + 進位（32 位元模擬）"
class Solution:
    def getSum(self, a: int, b: int) -> int:
        MASK = 0xFFFFFFFF
        MAX_INT = 0x7FFFFFFF
        a &= MASK
        b &= MASK
        while b:
            a, b = (a ^ b) & MASK, ((a & b) << 1) & MASK
        return a if a <= MAX_INT else ~(a ^ MASK)   # 第 31 位為 1：轉回負數
```

**`~(a ^ MASK)` 的意思**：`a ^ MASK` 把低 32 位全部取反（得到 32 位的 `~a`），再用 Python 的 `~` 取反一次——結果是一個高位全為 1 的負數，低 32 位與 a 相同。也就是把「32 位元二補數」解讀為 Python 的負整數。

時間 O(32)，空間 O(1)。

### 補充：在無固定寬度的語言中

Java/C++ 直接寫：

```text title="Java（對照用）"
while (b != 0) {
    int carry = (a & b) << 1;
    a = a ^ b;
    b = carry;
}
return a;
```

int 溢位會自然截斷，不需要遮罩。這說明了**演算法本身**很簡單，困難完全來自 Python 的整數模型。

## 知識遷移

- **XOR = 不進位加法**：[[0136]]、[[0268]] 中 XOR 的抵銷性質，正是因為它是 mod 2 的加法。
- **二補數表示**：負數 = 取反加一；理解它才能處理位元運算中的負數（[[0190]]、[[0191]] 只處理非負數，相對單純）。
- **硬體加法器**：本題的迭代就是**漣波進位加法器**（ripple-carry adder）的軟體版本。
- 不用乘除法做除法（LeetCode 29）：用位移與減法模擬長除法。
- **相關題目**：[[0002]]（鏈結串列上的逐位加法）、[[0007]]（32 位元溢位處理）、[[0043]]（大數乘法）。

```python test
s = Solution()
assert s.getSum(1, 2) == 3
assert s.getSum(2, 3) == 5
assert s.getSum(-1, 1) == 0
assert s.getSum(-12, -8) == -20
assert s.getSum(0, 0) == 0
assert s.getSum(-1000, 1000) == 0
for a in range(-60, 61, 7):
    for b in range(-60, 61, 11):
        assert s.getSum(a, b) == a + b
```
