---
summary: 回文是「兩端對稱」的性質，左右指標從兩端向內逐對比較，遇到非英數字元就跳過，O(1) 空間。
tags: [two pointers, string]
---

## 題目本質

把字串轉為小寫、移除所有**非英數字元**後，判斷是否為回文。

- `1 ≤ len(s) ≤ 2×10⁵`，由可列印 ASCII 組成
- `"A man, a plan, a canal: Panama" → True`；`"race a car" → False`；`" " → True`（清理後為空字串）

## 解法探索

### 回文 = 對稱位置相等

回文的定義是 `t[i] == t[len−1−i]` 對所有 i 成立。最直接的檢查方式：

1. 清理出新字串 `t`，與其反轉比較——O(n) 空間。
2. 不建新字串，**直接在原字串上用兩個指標指向對稱位置**，遇到要忽略的字元就跳過——O(1) 空間。

兩者時間都是 O(n)。第二種的思考價值在於：**「忽略某些字元」可以在指標移動時即時處理，不必先過濾。**

### 解法一：清理後反轉（過渡解法）

```python solution title="過濾 + 反轉 O(n) 空間"
class Solution:
    def isPalindrome(self, s: str) -> bool:
        t = [c.lower() for c in s if c.isalnum()]
        return t == t[::-1]
```

### 解法二：左右指標（核心解法）

#### 核心原理

不變量：`s[0..l-1]` 與 `s[r+1..]` 中的有效字元已兩兩對稱比對過。每一步先把 `l`、`r` 各自推進到下一個有效字元，比較後同時向內移。指標相遇或交錯時，所有對稱位置都已檢查。

```python solution title="雙指標 O(1) 空間"
class Solution:
    def isPalindrome(self, s: str) -> bool:
        l, r = 0, len(s) - 1
        while l < r:
            while l < r and not s[l].isalnum():
                l += 1
            while l < r and not s[r].isalnum():
                r -= 1
            if s[l].lower() != s[r].lower():
                return False
            l += 1
            r -= 1
        return True
```

**實作陷阱**
- 內層 while 也要檢查 `l < r`，否則全是符號的字串（如 `".,"`）會越界或交錯比較。
- `str.isalnum()` 對 Unicode 字母（如「中」）也回傳 True；本題限 ASCII 所以無妨。若面試要求手寫判斷，用 `'a' <= c <= 'z' or '0' <= c <= '9'`。

#### 複雜度

時間 O(n)（每個字元至多被兩指標各經過一次），空間 O(1)。

## 解法比較

| 解法 | 時間 | 空間 | 備註 |
|---|---|---|---|
| 過濾 + 反轉 | O(n) | O(n) | 最簡潔，Python 慣用 |
| 雙指標 | O(n) | O(1) | 面試期待；可提前結束 |

## 知識遷移

**通用思維：對撞指標（相向雙指標）**——當性質涉及「兩端對稱」或「兩端互相制約」時，從兩端向中間收縮。

- 「最多刪除一個字元後是否為回文」（LeetCode 680）：首次不匹配時，分別嘗試跳過左或右字元，各做一次本題的檢查。
- [[0005]]、[[0647]]：回文**子字串**，改為「從中心向外擴展」——同樣利用對稱，但方向相反。
- [[0167]]、[[0011]]、[[0042]]：相向雙指標的其他理由——不是對稱，而是「單調性讓我們可以安全丟棄一端」。

```python test
s = Solution()
assert s.isPalindrome("A man, a plan, a canal: Panama") is True
assert s.isPalindrome("race a car") is False
assert s.isPalindrome(" ") is True
assert s.isPalindrome(".,") is True
assert s.isPalindrome("0P") is False
assert s.isPalindrome("ab_a") is True
assert s.isPalindrome("a") is True
```
