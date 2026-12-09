---
summary: 「無重複」對子字串是單調的——合法視窗的子視窗也合法；所以右端擴張、遇重複就把左端推過上一次出現的位置，每個字元進出視窗各一次。
tags: [sliding window, hash map, last index]
---

## 題目本質

求字串 `s` 中**不含重複字元**的最長子字串（連續）長度。

- `0 ≤ len(s) ≤ 5×10⁴`，可含字母、數字、符號、空白
- `"abcabcbb" → 3`（"abc"）；`"bbbbb" → 1`；`"pwwkew" → 3`（"wke"；"pwke" 是子序列不是子字串）

## 解法探索

### 從枚舉子字串到滑動視窗

暴力：枚舉所有子字串 O(n²)，每個檢查重複 O(n) → O(n³)；用集合邊擴邊檢查可降到 O(n²)。

要更快，需要發現**單調性**：

> [!key]
> 若 `s[l..r]` 無重複，則它的任何子區間也無重複；若 `s[l..r]` 有重複，則任何包含它的區間也有重複。

這代表：固定右端 `r`，合法的左端是一段**連續區間** `[L(r), r]`，且隨 r 增加，`L(r)` **只會右移不會左移**（因為 `s[L(r−1)..r]` 若已有重複，更左的起點也必然有重複）。

兩個指標都只往右走 → 總移動量 O(n)。這就是滑動視窗的本質：**當答案區間的左右端都單調時，用兩個同向指標掃描。**

### 解法一：集合 + 收縮迴圈（核心解法）

右端納入 `s[r]` 前，若它已在視窗中，就不斷移除左端直到重複消失。

```python solution title="集合 + while 收縮"
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        window = set()
        l = best = 0
        for r, ch in enumerate(s):
            while ch in window:          # 收縮直到 ch 不重複
                window.remove(s[l])
                l += 1
            window.add(ch)
            best = max(best, r - l + 1)
        return best
```

複雜度：每個字元最多被加入一次、移除一次 → O(n)。空間 O(min(n, Σ))，Σ 為字元集大小。

### 解法二：記錄最後出現位置，左端直接跳躍（核心解法：優化收縮）

#### 思路推導

解法一的 while 是在一步步找「重複的那個 `ch` 上一次出現的位置」。如果記住每個字元**最後一次出現的索引** `last[ch]`，左端可以一步跳到 `last[ch] + 1`。

**陷阱**：`last[ch]` 可能在目前視窗左邊（早就被移出視窗的舊紀錄）。此時不能讓 `l` 往回跳，所以要取 `max`。

```python solution title="最後出現位置 + 跳躍"
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}
        l = best = 0
        for r, ch in enumerate(s):
            if ch in last and last[ch] >= l:   # 只有在視窗內的重複才需要處理
                l = last[ch] + 1
            last[ch] = r
            best = max(best, r - l + 1)
        return best
```

#### 反例（為何需要 `last[ch] >= l`）

`"abba"`：處理到最後的 `a`（r=3）時，`l` 已因第二個 b 跳到 2；`last['a'] = 0 < l`。若不檢查就設 `l = 1`，視窗變成 `"bba"`，長度 3，錯誤（正確為 2）。

#### Dry Run（`"pwwkew"`）

| r | ch | l（更新後） | 視窗 | best |
|---|---|---|---|---|
| 0 | p | 0 | p | 1 |
| 1 | w | 0 | pw | 2 |
| 2 | w | 2 | w | 2 |
| 3 | k | 2 | wk | 2 |
| 4 | e | 2 | wke | 3 |
| 5 | w | 3 | kew | 3 |

時間 O(n)，空間 O(min(n, Σ))。

## 解法比較

| 解法 | 時間 | 左端移動 | 備註 |
|---|---|---|---|
| 暴力 + 集合 | O(n²) | — | 枚舉所有起點 |
| 集合 + while | O(n) | 逐步 | 最通用的視窗模板 |
| 最後位置 + 跳躍 | O(n) | 一步到位 | 需處理過期紀錄 |

解法一是**可套用到大多數滑動視窗題的模板**；解法二利用本題特殊結構（違規原因可精確定位到一個索引）。

## 知識遷移

**可變長度滑動視窗模板（求最長合法視窗）**

```python title="最長合法視窗模板"
l = 0
for r in range(n):
    add(a[r])
    while not valid():      # 違規就收縮
        remove(a[l]); l += 1
    best = max(best, r - l + 1)
```

**適用條件**：合法性對區間具有單調性（子區間保持合法 / 超區間保持違規）。**失效條件**：若加入元素可能讓視窗從違規變回合法（例如含負數的「和 ≥ k」），左端不再單調，需要改用前綴和 + 單調佇列等其他方法。

**相關題目**
- [[0424]]：合法條件變成「視窗長度 − 最高頻次 ≤ k」。
- [[0076]]：求**最短**合法視窗——收縮發生在「合法時」。
- [[0567]]：固定長度視窗。
- [[0121]]：淘汰論證視角的雙指標。

```python test
s = Solution()
assert s.lengthOfLongestSubstring("abcabcbb") == 3
assert s.lengthOfLongestSubstring("bbbbb") == 1
assert s.lengthOfLongestSubstring("pwwkew") == 3
assert s.lengthOfLongestSubstring("") == 0
assert s.lengthOfLongestSubstring(" ") == 1
assert s.lengthOfLongestSubstring("abba") == 2
assert s.lengthOfLongestSubstring("dvdf") == 3
import random
random.seed(4)
for _ in range(300):
    t = "".join(random.choice("abcd") for _ in range(random.randint(0, 12)))
    exp = max([0] + [j - i for i in range(len(t)) for j in range(i + 1, len(t) + 1) if len(set(t[i:j])) == j - i])
    assert s.lengthOfLongestSubstring(t) == exp, t
```
