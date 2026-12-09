---
summary: 逐位檢查需要 32 次；n & (n − 1) 會清除最低位的 1，所以只需迴圈「1 的個數」次（Brian Kernighan 演算法）。
tags: [bit manipulation, popcount, Brian Kernighan]
---

## 題目本質

回傳正整數 n 的二進位表示中 `1` 的個數（漢明重量，Hamming weight / popcount）。

- `1 ≤ n ≤ 2³¹ − 1`
- `11 (1011₂) → 3`；`128 (10000000₂) → 1`；`2147483645 → 30`

## 解法探索

### 逐位檢查

`n & 1` 取最低位，然後 `n >>= 1` 右移，重複直到 n 為 0。迴圈次數 = 最高位的位置（最多 31 次）。

### 跳過所有的 0：`n & (n − 1)`

觀察 n − 1 的二進位：從最低位的 1 開始，該位變 0、它右邊的所有 0 變 1，更高的位不變。

```diagram title="n & (n − 1) 清除最低位的 1"
n      = 1011 0100
n − 1  = 1011 0011
n & (n−1) = 1011 0000    ← 最低位的 1 被清除，其他不變
```

> [!key]
> 每次 `n &= n − 1` 恰好清除一個 1。迴圈次數 = 1 的個數，與 0 的個數無關。

### 解法一：Brian Kernighan（核心解法）

```python solution title="n & (n − 1)"
class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            n &= n - 1                 # 清除最低位的 1
            count += 1
        return count
```

時間 O(k)，k 為 1 的個數（≤ 31）；空間 O(1)。

### 解法二：逐位檢查（補充解法）

```python solution title="逐位右移"
class Solution:
    def hammingWeight(self, n: int) -> int:
        count = 0
        while n:
            count += n & 1
            n >>= 1
        return count
```

### 補充：內建與查表

- Python 3.10+：`n.bit_count()`；或 `bin(n).count("1")`。
- 查表法：預先計算 0–255 的 popcount，把 32 位元拆成 4 個位元組查表相加。
- 平行加總（SWAR）：`n − ((n >> 1) & 0x55555555)` 等一系列遮罩運算，在 O(1) 次運算內完成，這是許多 CPU `popcnt` 指令出現前的經典技巧。

```python solution title="內建 bit_count"
class Solution:
    def hammingWeight(self, n: int) -> int:
        return bin(n).count("1")
```

## 知識遷移

**`n & (n − 1)` 與 `n & −n` 是兩個最常用的位元技巧**：

| 運算 | 效果 | 應用 |
|---|---|---|
| `n & (n − 1)` | 清除最低位的 1 | 計數 1、判斷 2 的冪（`n & (n−1) == 0`） |
| `n & −n` | 只保留最低位的 1 | 樹狀陣列（BIT）、[[0051]] 位元遮罩取可用位置 |

- [[0338]]：對 0..n 每個數求 popcount，利用 `popcount(n) = popcount(n & (n−1)) + 1` 做 DP。
- 漢明距離（LeetCode 461）：`popcount(x ^ y)`。
- [[0190]]：逐位處理的另一個應用。

```python test
s = Solution()
assert s.hammingWeight(11) == 3
assert s.hammingWeight(128) == 1
assert s.hammingWeight(2147483645) == 30
assert s.hammingWeight(1) == 1
for n in range(1, 2000):
    assert s.hammingWeight(n) == bin(n).count("1")
```
