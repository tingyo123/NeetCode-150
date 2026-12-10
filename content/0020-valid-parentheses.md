---
summary: 括號的匹配是「最近未閉合者優先」——後開的先關，正是堆疊的 LIFO；遇到右括號就檢查堆頂是否為對應的左括號。
tags: [stack, matching]
---

## 題目本質

字串只含 `()[]{}`，判斷是否有效：每個左括號都被**同類型**的右括號以**正確順序**閉合，且每個右括號都有對應的左括號。

- `1 ≤ len(s) ≤ 10⁴`
- `"()[]{}" → True`；`"(]" → False`；`"([)]" → False`；`"{[]}" → True`

## 解法探索

### 只有一種括號時

計數器就夠了：`(` 加一、`)` 減一，過程中不可為負、結束時為 0。

### 多種括號時計數失效

`"([)]"`：每種括號的計數都正確，但順序錯了。關鍵在於：**右括號必須匹配「最近一個尚未閉合」的左括號**。

> [!key]
> 「最近開啟的最先關閉」＝ 後進先出（LIFO）＝ 堆疊。左括號入堆；右括號出現時，堆頂必須是它的配對。

### 解法一：堆疊（核心解法）

```python solution title="堆疊 O(n)"
class Solution:
    def isValid(self, s: str) -> bool:
        pairs = {")": "(", "]": "[", "}": "{"}
        stack = []
        for ch in s:
            if ch in pairs:                        # 右括號
                if not stack or stack[-1] != pairs[ch]:
                    return False
                stack.pop()
            else:                                  # 左括號
                stack.append(ch)
        return not stack                           # 結束時不可有未閉合的左括號
```

**三種失敗情況都要覆蓋**
1. 右括號出現時堆疊為空：`")("`。
2. 堆頂類型不符：`"(]"`。
3. 結束時堆疊非空：`"(("`。

**小優化**：長度為奇數必定無效，可提早回傳。

#### 複雜度

時間 O(n)，空間 O(n)（全為左括號時）。

### 補充：反覆刪除成對括號（過渡解法）

不斷將 `"()"`、`"[]"`、`"{}"` 替換為空字串，直到不再變化，檢查是否為空。正確但最壞 O(n²)。它說明了有效括號的**遞迴結構**：有效字串一定包含一對相鄰的匹配括號，刪除後仍有效。

```python solution title="反覆刪除相鄰的成對括號"
class Solution:
    def isValid(self, s: str) -> bool:
        prev = None
        while s != prev:                      # 直到某一輪什麼都刪不掉
            prev = s
            s = s.replace("()", "").replace("[]", "").replace("{}", "")
        return s == ""
```

## 知識遷移

**堆疊的辨識線索**：「最近的、尚未處理的」元素需要被優先處理；巢狀結構；需要「回到上一層」。

- [[0150]]：逆波蘭表示式——運算元入堆，遇運算子彈出兩個。
- [[0022]]：生成所有有效括號——用「左右括號剩餘數」這個計數條件做回溯。
- [[0678]]：含萬用字元 `*` 的單一種括號——計數範圍 `[lo, hi]` 的貪婪法。
- 最長有效括號（LeetCode 32）：堆疊存索引，用來計算長度。
- 字串解碼（LeetCode 394）、簡化路徑（LeetCode 71）、編譯器的語法分析：都是巢狀結構的堆疊處理。

```python test
s = Solution()
assert s.isValid("()") is True
assert s.isValid("()[]{}") is True
assert s.isValid("(]") is False
assert s.isValid("([)]") is False
assert s.isValid("{[]}") is True
assert s.isValid("(") is False
assert s.isValid(")") is False
assert s.isValid("((") is False
assert s.isValid("([]){}") is True
```
