---
summary: 一個片段一旦包含字母 c，就必須延伸到 c 最後一次出現的位置；掃描時維護「目前片段必須延伸到的最遠位置」，走到它時就切一刀——每段都盡可能短，段數因此最多。
tags: [greedy, intervals, last occurrence]
---

## 題目本質

把字串 `s` 切成盡可能**多**的片段，使每個字母最多出現在一個片段中（同一字母的所有出現都在同一段）。回傳各片段的長度。

- `1 ≤ len(s) ≤ 500`，小寫字母
- `"ababcbacadefegdehijhklij" → [9,7,8]`（`ababcbaca`、`defegde`、`hijhklij`）；`"eccbbbbdec" → [10]`

## 解法探索

### 字母就是區間

字母 c 從第一次出現到最後一次出現，構成一個區間 `[first[c], last[c]]`。片段必須完整包含每個字母的區間。所以：

- 有重疊的字母區間必須在同一段（合併成一個大區間，[[0056]]）；
- 合併後互不重疊的大區間，就是答案的各個片段。

### 不需要真的建區間

從左到右掃描，片段從 `start` 開始。每遇到一個字母 c，目前片段至少要延伸到 `last[c]`：

> [!key]
> 維護 `end = max(end, last[s[i]])`。當 `i == end` 時，片段內所有字母的最後出現位置都 ≤ i——可以在這裡切一刀。這也是**最早**能切的位置，所以每段都盡可能短，總段數最多。

### 解法一：最後出現位置 + 貪婪切分（核心解法）

```python solution title="貪婪 O(n)"
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        last = {c: i for i, c in enumerate(s)}      # 後面的覆蓋前面的：得到最後出現位置
        res = []
        start = end = 0
        for i, c in enumerate(s):
            end = max(end, last[c])                 # 片段必須延伸到 c 的最後出現
            if i == end:                            # 片段內字母都不會再出現
                res.append(end - start + 1)
                start = i + 1
        return res
```

#### 為什麼這樣切最多

在 `i == end` 之前切，會把某個字母的出現拆到兩段；在 `i == end` 處切是最早的合法位置。每段都在最早可行的地方結束，剩下的字串最長，能切出的段數也最多（交換論證：任何最優解的第一刀都不會早於這裡，而在這裡切不會讓後面的選擇更差）。

時間 O(n)，空間 O(Σ) = O(26)。

### 補充解法：區間合併視角

```python solution title="建立字母區間後合併"
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        first, last = {}, {}
        for i, c in enumerate(s):
            first.setdefault(c, i)
            last[c] = i
        intervals = sorted((first[c], last[c]) for c in first)
        res = []
        cur_s, cur_e = intervals[0]
        for a, b in intervals[1:]:
            if a > cur_e:                           # 不重疊：前一段結束
                res.append(cur_e - cur_s + 1)
                cur_s, cur_e = a, b
            else:
                cur_e = max(cur_e, b)
        res.append(cur_e - cur_s + 1)
        return res
```

與 [[0056]] 的合併區間完全相同。解法一其實就是省略了建區間與排序——因為按字串順序掃描時，區間已經按起點排好了。

## 知識遷移

- **把約束轉成區間**：「同一類必須在一起」→ 每類形成一個區間，再做區間合併。
- **掃描時維護「必須延伸到的最遠位置」**：與 [[0055]]、[[0045]] 的 `reach`/`farthest` 是同一個模式。
- **相關題目**：[[0056]]（區間合併）、[[0435]]、[[0045]]。

```python test
s = Solution()
assert s.partitionLabels("ababcbacadefegdehijhklij") == [9,7,8]
assert s.partitionLabels("eccbbbbdec") == [10]
assert s.partitionLabels("a") == [1]
assert s.partitionLabels("abc") == [1,1,1]
assert s.partitionLabels("abca") == [4]
assert s.partitionLabels("caedbdedda") == [1,9]
```
