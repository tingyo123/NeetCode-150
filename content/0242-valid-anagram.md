---
summary: 異位詞＝字元的多重集合相同；比較「每個字元出現次數」即可，順序資訊是多餘的。
tags: [counting, hash map, sorting]
---

## 題目本質

判斷字串 `t` 是否為 `s` 的異位詞（anagram）：兩者由**完全相同的字元、相同的次數**組成，只是順序不同。

- `1 ≤ len(s), len(t) ≤ 5×10⁴`，只含小寫英文字母
- `s="anagram", t="nagaram" → True`；`s="rat", t="car" → False`
- 進階：若含 Unicode 字元怎麼辦？

## 解法探索

### 抓住「不變量」

「重新排列」會改變順序，但不會改變**每個字元出現的次數**。反過來說，只要每個字元次數都相同，就一定能重排成對方。所以異位詞判定 ⇔ 兩個字串的**字元頻率表相等**。

要比較頻率，可以：
- 排序：把順序「標準化」，兩個異位詞排序後完全相同。
- 計數：直接算出頻率表比較。

### 解法一：排序（過渡解法）

`sorted(s) == sorted(t)`，O(n log n)。簡潔，但做了多餘的事——我們不需要完整的順序，只需要次數。

### 解法二：計數（核心解法）

#### 思路推導

字母只有 26 種，頻率表可以用長度 26 的陣列。用「`s` 加一、`t` 減一」的方式只維護一張表：最後全為 0 ⇔ 兩者頻率相同。長度不同可以先排除。

```python solution title="固定大小計數陣列"
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        if len(s) != len(t):
            return False
        count = [0] * 26
        for a, b in zip(s, t):
            count[ord(a) - ord('a')] += 1
            count[ord(b) - ord('a')] -= 1
        return all(c == 0 for c in count)
```

#### 進階：Unicode

字元集不再是 26 個時，固定陣列不適用，改用雜湊表（`Counter`）。這也是 Python 中最自然的寫法：

```python solution title="Counter（支援任意字元）"
class Solution:
    def isAnagram(self, s: str, t: str) -> bool:
        return len(s) == len(t) and Counter(s) == Counter(t)
```

> [!warn]
> 嚴格來說，Unicode 還有「組合字元」問題（例如 é 可以是單一碼位，也可以是 e + 重音符號）。真正需要時要先做 Unicode 正規化（`unicodedata.normalize`），面試中提及即可。

#### 複雜度

時間 O(n)；空間 O(1)（26 格）或 O(k)（k 為不同字元數）。

## 解法比較

| 解法 | 時間 | 空間 | 備註 |
|---|---|---|---|
| 排序 | O(n log n) | O(n) | 寫法最短，做了多餘的排序工作 |
| 26 格計數 | O(n) | O(1) | 字元集固定且小 |
| `Counter` | O(n) | O(k) | 任意字元集 |

## 知識遷移

**通用思維**：當問題「與順序無關」時，用**頻率表**或**排序後的標準形**作為等價類的代表。

- [[0049]]：把頻率表（或排序後字串）當作雜湊鍵，將所有異位詞分組——本題的「比較」變成「分組」。
- [[0567]]、[[0076]]：在滑動視窗中維護頻率表，判斷視窗是否為某字串的排列或覆蓋它。本題的「加一減一、看是否全零」技巧，在那裡會被優化為「追蹤有多少個字元已匹配」。
- [[0347]]：頻率表之後再依頻率取前 k 名。

**失效條件**：若問題與順序有關（例如子序列、回文），頻率表會丟失必要資訊。不過頻率仍可作為**必要條件**快速剪枝，例如「能否重排成回文」只要求最多一個字元出現奇數次。

```python test
s = Solution()
assert s.isAnagram("anagram", "nagaram") is True
assert s.isAnagram("rat", "car") is False
assert s.isAnagram("a", "ab") is False
assert s.isAnagram("ab", "a") is False
assert s.isAnagram("aacc", "ccac") is False
assert s.isAnagram("listen", "silent") is True
```
