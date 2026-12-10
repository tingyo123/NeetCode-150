---
summary: 逐位取出 n 的最低位、接到結果的最低位並左移，做滿 32 次（前導零也要反轉到尾端）；也可以用分治遮罩在 5 步內完成交換。
tags: [bit manipulation, bit reversal, divide and conquer]
---

## 題目本質

反轉一個 **32 位元無號整數**的二進位位元順序。

- 輸入視為 32 位元（Python 中以非負整數傳入）
- `00000010100101000001111010011100 (43261596) → 00111001011110000010100101000000 (964176192)`
- 進階：若函式會被頻繁呼叫，如何優化？

## 解法探索

### 逐位搬移

反轉 = 原本第 i 位放到第 31−i 位。從 n 的最低位開始逐位取出，依序放到結果中：每取一位，就把結果左移一位再放進最低位——先放進去的位元會被推得越來越高。

> [!key]
> 必須**固定做 32 次**，不能在 n 變成 0 時提早停止：n 的高位前導零反轉後會變成結果的低位零，少做幾次就等於少左移幾位，結果錯誤。

### 解法一：逐位反轉（核心解法）

```python solution title="逐位 32 次"
class Solution:
    def reverseBits(self, n: int) -> int:
        res = 0
        for _ in range(32):
            res = (res << 1) | (n & 1)      # 取 n 的最低位，接到 res 的最低位
            n >>= 1
        return res
```

時間 O(32)，空間 O(1)。

### 解法二：分治交換（補充解法：進階）

反轉 32 位元 = 交換前後 16 位、再在每個 16 位內交換前後 8 位、……、最後交換相鄰的每一位。每一步都能用遮罩一次完成：

```python solution title="分治遮罩 5 步"
class Solution:
    def reverseBits(self, n: int) -> int:
        n = ((n >> 16) | (n << 16)) & 0xFFFFFFFF
        n = ((n & 0xFF00FF00) >> 8) | ((n & 0x00FF00FF) << 8)
        n = ((n & 0xF0F0F0F0) >> 4) | ((n & 0x0F0F0F0F) << 4)
        n = ((n & 0xCCCCCCCC) >> 2) | ((n & 0x33333333) << 2)
        n = ((n & 0xAAAAAAAA) >> 1) | ((n & 0x55555555) << 1)
        return n
```

遮罩說明：`0xFF00FF00` 選出每 16 位中的高 8 位；`0xCCCCCCCC`（1100…）選出每 4 位中的高 2 位；`0xAAAAAAAA`（1010…）選出每 2 位中的高位。

**Python 注意**：整數沒有固定寬度，左移後必須用 `& 0xFFFFFFFF` 截斷（第一步），後續步驟的遮罩已經限制在 32 位內。

### 補充：查表（頻繁呼叫時）

預先計算 0–255 每個位元組的反轉結果，把 32 位拆成 4 個位元組，查表後以相反的順序組合。每次呼叫只需 4 次查表。這是「以空間換時間」的典型優化。

```python solution title="位元組查表"
class Solution:
    TABLE = [int(f"{b:08b}"[::-1], 2) for b in range(256)]   # TABLE[b]：位元組 b 的 8 位反轉

    def reverseBits(self, n: int) -> int:
        res = 0
        for _ in range(4):
            res = (res << 8) | self.TABLE[n & 0xFF]   # 取最低位元組、反轉後接到結果尾端
            n >>= 8
        return res
```

最低的位元組最先被取出，反轉後最終位於最高位——4 個位元組的順序與每個位元組內部同時被反轉。

## 知識遷移

- **固定寬度的位元運算**：Python 的整數是無限精度，處理 32 位元題目時要注意截斷（[[0371]] 的負數處理更需要小心）。
- **分治交換的模式**也用於 popcount 的 SWAR 寫法（[[0191]]）。
- 位元反轉在 FFT（快速傅立葉轉換）中用於「位元反轉排列」。
- **相關題目**：[[0191]]、[[0007]]（十進位數字的反轉，需要處理溢位）、[[0371]]。

```python test
s = Solution()
assert s.reverseBits(43261596) == 964176192
assert s.reverseBits(4294967293) == 3221225471
assert s.reverseBits(0) == 0
assert s.reverseBits(1) == 2147483648
random.seed(257)
for _ in range(500):
    x = random.getrandbits(32)
    assert s.reverseBits(x) == int(format(x, "032b")[::-1], 2)
```
