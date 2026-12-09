---
summary: 最後一段解碼要嘛是一位數（1–9）、要嘛是兩位數（10–26）；dp[i] = (末位合法 ? dp[i−1] : 0) + (末兩位合法 ? dp[i−2] : 0)。'0' 不能單獨解碼是所有陷阱的來源。
tags: [dynamic programming, string, counting, conditional transition]
---

## 題目本質

字母依 `A→"1"`、`B→"2"`、…、`Z→"26"` 編碼。給定只含數字的字串 `s`，求解碼方式的數量。

- `1 ≤ len(s) ≤ 100`，答案在 32 位元範圍內
- `"12" → 2`（AB、L）；`"226" → 3`（BZ、VF、BBF）；`"06" → 0`（`"06"` 不是合法編碼，`"0"` 也不是）

## 解法探索

### 與爬樓梯同構，但轉移有條件

把字串切成若干段，每段是 1 位或 2 位——就像 [[0070]] 每次爬 1 或 2 階。差別在於**不是每一步都合法**：

- 一位數段：必須是 `'1'..'9'`（`'0'` 不能單獨解碼）。
- 兩位數段：必須在 `"10".."26"` 之間（`"05"` 這種前導零不合法）。

> [!key]
> `dp[i]` = 前 i 個字元 `s[:i]` 的解碼方式數，`dp[0] = 1`（空字串一種方式）。
> `dp[i] = (s[i−1] != '0' ? dp[i−1] : 0) + (10 ≤ int(s[i−2:i]) ≤ 26 ? dp[i−2] : 0)`

### 解法一：滾動 DP（核心解法）

```python solution title="DP O(n) / O(1)"
class Solution:
    def numDecodings(self, s: str) -> int:
        prev2, prev1 = 0, 1                        # dp[i-2], dp[i-1]；dp[0] = 1，dp[-1] 視為 0
        for i in range(1, len(s) + 1):
            cur = 0
            if s[i - 1] != "0":
                cur += prev1                       # 最後一段是一位數
            if i >= 2 and "10" <= s[i - 2:i] <= "26":
                cur += prev2                       # 最後一段是兩位數
            prev2, prev1 = prev1, cur
        return prev1
```

字串比較 `"10" <= t <= "26"`：兩者都是兩位數字字串，字典序與數值順序一致，且自動排除前導零（`"05" < "10"`）。

#### Dry Run（`"226"`）

| i | 末位 | 末兩位 | dp[i] |
|---|---|---|---|
| 0 | | | 1 |
| 1 | 2 ✓ | — | 1 |
| 2 | 2 ✓ | 22 ✓ | 1 + 1 = 2 |
| 3 | 6 ✓ | 26 ✓ | 2 + 1 = 3 |

**含 0 的情況**：`"10"` → i=2 時末位 `0` 不合法、末兩位 `10` 合法，dp = dp[0] = 1。`"100"` → i=3 時末位 0 不合法、末兩位 `00` 不合法，dp = 0，之後也一直為 0。

時間 O(n)，空間 O(1)。

### 解法二：記憶化遞迴（補充解法）

從前往後：`ways(i)` = 從位置 i 開始的後綴解碼數。`s[i] == '0'` 時直接 0；否則 `ways(i+1)` 加上（若兩位合法）`ways(i+2)`。

```python solution title="記憶化遞迴"
class Solution:
    def numDecodings(self, s: str) -> int:
        @lru_cache(maxsize=None)
        def ways(i):
            if i == len(s):
                return 1
            if s[i] == "0":
                return 0                           # 0 不能作為一段的開頭
            res = ways(i + 1)
            if i + 1 < len(s) and int(s[i:i + 2]) <= 26:
                res += ways(i + 2)
            return res
        return ways(0)
```

這個版本把「不能以 0 開頭」放在最前面檢查，兩位數只需檢查 ≤ 26——因為開頭非 0 已經保證 ≥ 10。

## 知識遷移

- **條件轉移**：DP 的轉移不一定總是存在；寫下每個轉移的**合法條件**，並用例子（尤其是含 0 的）驗證。
- **Decode Ways II**（LeetCode 639）：加入萬用字元 `*`（代表 1–9），每個轉移的係數變成「有幾種合法的對應方式」。
- **切割字串型 DP**：[[0139]]（最後一段是字典中的單字）、[[0131]]（最後一段是回文）——共同結構是「`dp[i]` 由所有合法的最後一段 `s[j:i]` 轉移而來」。

```python test
s = Solution()
assert s.numDecodings("12") == 2
assert s.numDecodings("226") == 3
assert s.numDecodings("06") == 0
assert s.numDecodings("0") == 0
assert s.numDecodings("10") == 1
assert s.numDecodings("100") == 0
assert s.numDecodings("2101") == 1
assert s.numDecodings("27") == 1
assert s.numDecodings("11106") == 2
assert s.numDecodings("1" * 40) == 165580141
```
