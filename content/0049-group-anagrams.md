---
summary: 分組的關鍵是為每個等價類設計「標準形」當雜湊鍵——排序後字串或 26 維計數元組，同組字串鍵必相同、異組必不同。
tags: [hash map, canonical form, counting]
---

## 題目本質

將字串陣列 `strs` 中互為異位詞的字串分在同一組，回傳所有分組（順序不限）。

- `1 ≤ len(strs) ≤ 10⁴`，`0 ≤ len(strs[i]) ≤ 100`，只含小寫字母
- `["eat","tea","tan","ate","nat","bat"] → [["bat"],["nat","tan"],["ate","eat","tea"]]`
- 注意空字串 `""` 也是合法輸入，且多個空字串彼此是異位詞。

## 解法探索

### 從「兩兩比較」到「標準形」

延續 [[0242]]：可以對每對字串判斷是否為異位詞，但 n 個字串兩兩比較是 O(n²·k)，n = 10⁴ 時太慢。

分組問題的經典轉化：**為每個等價類找一個代表（標準形，canonical form）**。若函式 `key(s)` 滿足

> [!key]
> `key(a) == key(b)` ⇔ `a` 與 `b` 互為異位詞

那麼只要把每個字串丟進 `groups[key(s)]`，一次掃描就完成分組。問題變成：**什麼樣的 key 滿足這個條件？**

- **排序後字串**：異位詞排序後完全一樣；非異位詞排序後必不同。
- **26 維計數**：異位詞的字母頻率相同；頻率相同必為異位詞（[[0242]] 的結論）。

### 解法一：排序後字串作鍵（核心解法）

```python solution title="排序鍵 O(n·k log k)"
class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for s in strs:
            groups["".join(sorted(s))].append(s)
        return list(groups.values())
```

時間 O(n · k log k)，k 為最長字串長度；空間 O(n·k) 存放鍵與結果。

### 解法二：計數元組作鍵（補充解法）

把 26 格計數轉成 `tuple`（`list` 不可雜湊，不能當 `dict` 鍵）。計算鍵只要 O(k)，省掉排序的 log k。

```python solution title="計數鍵 O(n·k)"
class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for s in strs:
            cnt = [0] * 26
            for ch in s:
                cnt[ord(ch) - 97] += 1
            groups[tuple(cnt)].append(s)
        return list(groups.values())
```

時間 O(n·(k + 26))，空間 O(n·26) 存鍵。

> [!note]
> 理論上計數鍵較快，但在 Python 中，`sorted` 是 C 實作，而計數迴圈是逐字元的 Python 位元碼；k ≤ 100 時，排序鍵實測往往更快。**漸近複雜度與實際常數要分開看**。

**實作陷阱**：若用字串拼接計數當鍵（如 `"1,0,2,..."`），必須加分隔符號，否則 `[1,11]` 與 `[11,1]` 會拼成相同的 `"111"`。用 `tuple` 就沒有這個問題。

## 解法比較

| 解法 | 鍵的計算 | 總時間 | 何時較好 |
|---|---|---|---|
| 排序鍵 | O(k log k) | O(n·k log k) | 字串短、字元集大或未知 |
| 計數鍵 | O(k + Σ) | O(n·k) | 字串長、字元集小且固定（Σ=26） |

## 知識遷移

**通用模板：以標準形分組**

```python title="標準形分組模板"
groups = defaultdict(list)
for item in items:
    groups[canonical(item)].append(item)
```

設計 `canonical` 的原則：**等價的元素映射到同一鍵、不等價的映射到不同鍵**，並且鍵可雜湊。

**相關變形**
- 「移位字串分組」（LeetCode 249，`abc`、`bcd`、`xyz` 同組）：標準形是「相鄰字元差值序列（mod 26）」。
- 判斷兩個字串是否「同構」（LeetCode 205）：標準形是「每個字元第一次出現的位置序列」。
- [[0271]]：同樣需要小心「拼接後是否仍能唯一還原」——那題用長度前綴解決分隔問題。
- [[0347]]：先計數，再依頻率「分桶」，也是以某屬性為鍵的分組。

```python test
s = Solution()
norm = lambda g: sorted(sorted(x) for x in g)
assert norm(s.groupAnagrams(["eat","tea","tan","ate","nat","bat"])) == norm([["bat"],["nat","tan"],["ate","eat","tea"]])
assert norm(s.groupAnagrams([""])) == [[""]]
assert norm(s.groupAnagrams(["a"])) == [["a"]]
assert norm(s.groupAnagrams(["", "", "b"])) == norm([["", ""], ["b"]])
assert norm(s.groupAnagrams(["bdddddddddd","bbbbbbbbbbc"])) == norm([["bdddddddddd"],["bbbbbbbbbbc"]])
```
