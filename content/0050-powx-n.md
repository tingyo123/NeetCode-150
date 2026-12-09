---
summary: xⁿ = (x^(n/2))²，奇數時再乘一個 x——每次指數減半，O(log n)；迭代版依 n 的二進位逐位決定是否把目前的 x^(2^k) 乘入答案。負指數取倒數。
tags: [math, fast exponentiation, divide and conquer, binary]
---

## 題目本質

實作 `pow(x, n)`，計算 xⁿ。

- `-100.0 < x < 100.0`，`-2³¹ ≤ n ≤ 2³¹ − 1`，n 為整數；x ≠ 0 或 n > 0；結果在 `[-10⁴, 10⁴]` 內
- `x=2.0, n=10 → 1024.0`；`x=2.1, n=3 → 9.261`；`x=2.0, n=-2 → 0.25`

## 解法探索

### 逐次相乘太慢

乘 n 次是 O(n)，n 可達 2×10⁹。

### 指數減半

> [!key]
> - n 為偶數：`xⁿ = (x^(n/2))²`
> - n 為奇數：`xⁿ = x · (x^((n−1)/2))²`
>
> 每一步把指數砍半，只需 O(log n) 次乘法。關鍵是 `x^(n/2)` **只算一次**再平方，而不是遞迴計算兩次（那會退回 O(n)）。

**負指數**：`x⁻ⁿ = 1 / xⁿ`。先取 `x = 1/x`、`n = −n`。在 Python 中 `−(−2³¹)` 不會溢位；在 C++/Java 的 int 中會，需要用 long。

### 解法一：遞迴（核心解法）

```python solution title="遞迴快速冪 O(log n)"
class Solution:
    def myPow(self, x: float, n: int) -> float:
        def power(b, e):
            if e == 0:
                return 1.0
            half = power(b, e // 2)          # 只算一次
            return half * half * (b if e % 2 else 1.0)

        return power(x, n) if n >= 0 else 1.0 / power(x, -n)
```

時間 O(log n)，空間 O(log n)（遞迴深度約 31）。

### 解法二：迭代（二進位拆解，核心解法）

把 n 寫成二進位，例如 `13 = 1101₂ = 8 + 4 + 1`，則 `x¹³ = x⁸ · x⁴ · x¹`。從最低位開始，維護 `base = x^(2^k)`（每輪平方一次）；若 n 的第 k 位是 1，就把 base 乘入答案。

```python solution title="迭代快速冪"
class Solution:
    def myPow(self, x: float, n: int) -> float:
        if n < 0:
            x, n = 1 / x, -n
        res, base = 1.0, x
        while n:
            if n & 1:                        # 此位為 1：乘上 x^(2^k)
                res *= base
            base *= base                     # x^(2^k) → x^(2^(k+1))
            n >>= 1
        return res
```

時間 O(log n)，空間 O(1)。

### 過渡：逐次相乘

```python title="線性相乘 O(n)（n 達 2×10⁹ 時會逾時，僅供對照）"
class Solution:
    def myPow(self, x: float, n: int) -> float:
        res = 1.0
        for _ in range(abs(n)):
            res *= x
        return res if n >= 0 else 1 / res
```

它揭示的瓶頸是：`x^k` 的計算沒有重用任何中間結果；快速冪則讓每個 `x^(2^k)` 都由前一個平方得到。

## 解法比較

| 解法 | 時間 | 空間 |
|---|---|---|
| 逐次相乘 | O(n) | O(1) |
| 遞迴快速冪 | O(log n) | O(log n) |
| 迭代快速冪 | O(log n) | O(1) |

## 知識遷移

- **快速冪是「重複平方」的通用框架**，只要運算滿足結合律：
  - 模冪 `pow(a, b, m)`（RSA、Miller-Rabin）。
  - **矩陣快速冪**：費氏數（[[0070]] 的 O(log n) 解）、線性遞推、圖上長度為 k 的路徑數。
  - 字串 / 置換的重複套用。
- **二進位拆解**：任何「重複做 n 次」都可以拆成 log n 個「做 2^k 次」的組合——二元提升（binary lifting）求 LCA 也是同一思想。
- **相關題目**：[[0070]]、[[0043]]、[[0371]]（位元運算）。

```python test
s = Solution()
assert abs(s.myPow(2.0, 10) - 1024.0) < 1e-9
assert abs(s.myPow(2.1, 3) - 9.261) < 1e-9
assert abs(s.myPow(2.0, -2) - 0.25) < 1e-12
assert s.myPow(1.0, -2147483648) == 1.0
assert abs(s.myPow(-2.0, 3) + 8.0) < 1e-9
assert s.myPow(0.0, 5) == 0.0
assert abs(s.myPow(1.00001, 123456) - 1.00001 ** 123456) < 1e-6
for x in (0.5, 1.5, -1.3, 3.0):
    for n in range(-10, 11):
        if x == 0 and n <= 0: continue
        assert abs(s.myPow(x, n) - x ** n) <= 1e-9 * max(1, abs(x ** n))
```
