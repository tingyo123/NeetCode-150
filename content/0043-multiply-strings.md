---
summary: 第 i 位與第 j 位的乘積貢獻到結果的第 i+j 與 i+j+1 位；先把所有部分積累加到長度 m+n 的陣列，最後（或邊累加邊）處理進位、去掉前導零。
tags: [math, string, big integer, grade-school multiplication]
---

## 題目本質

兩個以字串表示的非負整數 `num1`、`num2`，回傳它們的乘積（也以字串表示）。**不能**使用內建的大整數函式庫或直接把輸入轉成整數。

- `1 ≤ len ≤ 200`，只含數字，除了 `"0"` 本身外沒有前導零
- `"2" × "3" → "6"`；`"123" × "456" → "56088"`

## 解法探索

### 直式乘法的位置規律

結果最多有 `m + n` 位（例如 99 × 99 = 9801，2 + 2 = 4 位）。直式乘法中，`num1[i] × num2[j]` 這個部分積（最多兩位數）落在哪裡？

以字串索引（最高位為 0）來看，`num1[i]` 的位值是 `10^(m−1−i)`、`num2[j]` 是 `10^(n−1−j)`，乘積的位值是 `10^(m+n−2−i−j)`。在長度 m+n 的結果陣列中（同樣最高位為 0），這對應索引 `i + j + 1`；進位則落到 `i + j`。

> [!key]
> `num1[i] × num2[j]` 加到 `res[i + j + 1]`，其進位加到 `res[i + j]`。

```diagram title="123 × 456"
            1   2   3      (i = 0,1,2)
          × 4   5   6      (j = 0,1,2)
  res 索引: 0  1  2  3  4  5
  3×6=18 → i+j+1 = 5（寫 8），進位 1 → 索引 4
  2×6=12 → 索引 4 ……
```

### 解法一：位置陣列 + 邊累加邊進位（核心解法）

從低位往高位（i、j 都由大到小）處理，每次把乘積加上 `res[i+j+1]` 目前的值，個位寫回 `i+j+1`、十位加到 `i+j`。

```python solution title="直式乘法 O(mn)"
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        if num1 == "0" or num2 == "0":
            return "0"
        m, n = len(num1), len(num2)
        res = [0] * (m + n)
        for i in range(m - 1, -1, -1):
            a = ord(num1[i]) - 48
            for j in range(n - 1, -1, -1):
                total = a * (ord(num2[j]) - 48) + res[i + j + 1]
                res[i + j + 1] = total % 10
                res[i + j] += total // 10            # 進位；可能暫時 >= 10，之後會被處理
        start = 0
        while start < len(res) - 1 and res[start] == 0:   # 去掉前導零
            start += 1
        return "".join(map(str, res[start:]))
```

**`res[i + j]` 暫時超過 9 會出錯嗎？** 不會：之後處理到 `(i, j−1)` 或 `(i−1, j)` 時，`res[i+j]` 會作為「目前值」被加入 total 並重新分配進位。最外層的 `res[0]` 由於最終結果 < 10^(m+n)，必然 ≤ 9。

時間 O(m·n) = 4×10⁴，空間 O(m + n)。

### 解法二：先全部累加，最後統一進位（補充解法）

先把所有 `num1[i] × num2[j]` 加到 `res[i+j+1]`（不處理進位），最後從右往左一次性進位。邏輯更清楚，把「計算」與「正規化」分開。

```python solution title="先累加後進位"
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        m, n = len(num1), len(num2)
        res = [0] * (m + n)
        for i in range(m):
            for j in range(n):
                res[i + j + 1] += int(num1[i]) * int(num2[j])
        for k in range(m + n - 1, 0, -1):             # 從最低位往前進位
            res[k - 1] += res[k] // 10
            res[k] %= 10
        s = "".join(map(str, res)).lstrip("0")
        return s or "0"
```

每個位置在進位前最多累加 min(m, n) 個 81，數值不大，Python 中完全安全。

### 補充：Karatsuba

把每個數拆成高低兩半，用 3 次（而非 4 次）乘法遞迴計算，O(n^1.585)。Python 內建的大整數乘法在大數時就使用 Karatsuba。對本題的長度（200 位）沒有必要。

```python solution title="Karatsuba（只用逐位運算）"
class Solution:
    def multiply(self, num1: str, num2: str) -> str:
        def add(a, b):                        # 十進位字串相加
            res, carry, i, j = [], 0, len(a) - 1, len(b) - 1
            while i >= 0 or j >= 0 or carry:
                carry += (ord(a[i]) - 48 if i >= 0 else 0) + (ord(b[j]) - 48 if j >= 0 else 0)
                res.append(chr(carry % 10 + 48))
                carry //= 10
                i -= 1
                j -= 1
            return "".join(reversed(res)).lstrip("0") or "0"

        def sub(a, b):                        # 十進位字串相減（a ≥ b）
            res, borrow, i, j = [], 0, len(a) - 1, len(b) - 1
            while i >= 0:
                v = ord(a[i]) - 48 - borrow - (ord(b[j]) - 48 if j >= 0 else 0)
                borrow = 1 if v < 0 else 0
                res.append(chr(v + 10 * borrow + 48))
                i -= 1
                j -= 1
            return "".join(reversed(res)).lstrip("0") or "0"

        def kara(x, y):
            n = max(len(x), len(y))
            if n == 1:                        # 單一位數：直接相乘
                return str((ord(x) - 48) * (ord(y) - 48))
            x, y = x.zfill(n), y.zfill(n)
            m = (n + 1) // 2                  # 低半部的位數
            a, b = x[:-m], x[-m:]             # x = a·10^m + b
            c, d = y[:-m], y[-m:]             # y = c·10^m + d
            ac = kara(a, c)
            bd = kara(b, d)
            ad_bc = sub(sub(kara(add(a, b), add(c, d)), ac), bd)   # 第 3 次乘法換掉 ad 與 bc 兩次
            return add(add(ac + "0" * (2 * m), ad_bc + "0" * m), bd)

        return kara(num1, num2)
```

三次遞迴乘法：T(n) = 3T(n/2) + O(n) → O(n^log₂3) ≈ O(n^1.585)。

## 知識遷移

- **大數運算**：字串相加（LeetCode 415）、[[0066]]（加一）、[[0002]]（鏈結串列相加）——都是「逐位運算 + 進位」。
- **卷積結構**：`res[k] = Σ num1[i]·num2[k−i]` 是多項式乘法 / 離散卷積；FFT 可以在 O(n log n) 完成大數乘法。
- **相關題目**：[[0050]]（另一種數學運算的加速）、[[0371]]。

```python test
s = Solution()
assert s.multiply("2", "3") == "6"
assert s.multiply("123", "456") == "56088"
assert s.multiply("0", "52") == "0"
assert s.multiply("9", "9") == "81"
assert s.multiply("999", "999") == "998001"
random.seed(271)
for _ in range(200):
    a = str(random.randint(0, 10 ** random.randint(1, 30)))
    b = str(random.randint(0, 10 ** random.randint(1, 30)))
    assert s.multiply(a, b) == str(int(a) * int(b))
```
