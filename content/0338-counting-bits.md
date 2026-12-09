---
summary: 每個數的 popcount 都能由一個更小的數推得：bits[i] = bits[i >> 1] + (i & 1)（去掉最低位），或 bits[i] = bits[i & (i−1)] + 1（去掉最低位的 1）——一維 DP，O(n)。
tags: [bit manipulation, dynamic programming, popcount]
---

## 題目本質

對 `0 ≤ i ≤ n` 的每個 i，計算其二進位中 1 的個數，回傳長度 n+1 的陣列。

- `0 ≤ n ≤ 10⁵`
- `n=2 → [0,1,1]`；`n=5 → [0,1,1,2,1,2]`
- 進階：O(n) 時間（不使用內建 popcount），單次掃描。

## 解法探索

### 逐一計算

對每個數用 [[0191]] 的方法，O(n log n)（每個數最多 17 位元）。

### 利用更小的數

`i` 與某個更小的數之間有簡單的位元關係，若那個數的答案已知，`bits[i]` 就能 O(1) 得到：

> [!key]
> - **右移一位**：`i >> 1` 是去掉最低位的 i，`bits[i] = bits[i >> 1] + (i & 1)`。
> - **清除最低位的 1**：`i & (i − 1)` 比 i 少一個 1，`bits[i] = bits[i & (i − 1)] + 1`。
>
> 兩者引用的數都 < i，由小到大計算即可。

這是「DP 的狀態轉移來自問題本身的代數結構」的好例子。

### 解法一：右移 DP（核心解法）

```python solution title="bits[i >> 1] + (i & 1)"
class Solution:
    def countBits(self, n: int) -> List[int]:
        bits = [0] * (n + 1)
        for i in range(1, n + 1):
            bits[i] = bits[i >> 1] + (i & 1)
        return bits
```

時間 O(n)，空間 O(n)（輸出）。

### 解法二：清除最低位的 1（核心解法）

```python solution title="bits[i & (i−1)] + 1"
class Solution:
    def countBits(self, n: int) -> List[int]:
        bits = [0] * (n + 1)
        for i in range(1, n + 1):
            bits[i] = bits[i & (i - 1)] + 1
        return bits
```

### 補充：最高位偏移

設 `offset` 是 ≤ i 的最大 2 的冪，`bits[i] = 1 + bits[i − offset]`（去掉最高位）。每當 i 達到新的 2 的冪就更新 offset。NeetCode 的影片解法即此版本。

```python solution title="去掉最高位"
class Solution:
    def countBits(self, n: int) -> List[int]:
        bits = [0] * (n + 1)
        offset = 1
        for i in range(1, n + 1):
            if offset * 2 == i:
                offset = i
            bits[i] = 1 + bits[i - offset]
        return bits
```

## 解法比較

| 轉移 | 依賴的較小數 | 意義 |
|---|---|---|
| `bits[i >> 1] + (i & 1)` | i // 2 | 去掉最低位 |
| `bits[i & (i−1)] + 1` | 清除最低位的 1 | Brian Kernighan |
| `bits[i − offset] + 1` | 去掉最高位 | 每個 2 的冪區段重複前一段 + 1 |

## 知識遷移

- **由數字結構推導 DP 轉移**：這裡的「子問題」不是前一項，而是二進位上相關的數。
- **位元 DP / 狀態壓縮**：用整數表示集合時，`mask & (mask − 1)`、`mask >> 1` 等運算常用來枚舉子集或定義轉移（旅行推銷員問題的 bitmask DP）。
- **相關題目**：[[0191]]、[[0078]]（位元枚舉子集）、[[0070]]（一維 DP 的基本形）。

```python test
s = Solution()
assert s.countBits(2) == [0,1,1]
assert s.countBits(5) == [0,1,1,2,1,2]
assert s.countBits(0) == [0]
assert s.countBits(100000) == [bin(i).count("1") for i in range(100001)]
```
