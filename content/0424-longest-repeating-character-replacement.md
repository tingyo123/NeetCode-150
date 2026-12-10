---
summary: 視窗可改成全同字元 ⇔ 視窗長度 − 最高頻次 ≤ k；而 maxFreq 不必在收縮時下修，因為只有它變大時答案才可能變大。
tags: [sliding window, counting, non-shrinking window]
---

## 題目本質

字串 `s` 只含大寫字母，最多可將 `k` 個字元替換成任意大寫字母。求替換後「全部相同字母」的最長子字串長度。

- `1 ≤ len(s) ≤ 10⁵`，`0 ≤ k ≤ len(s)`
- `s="ABAB", k=2 → 4`；`s="AABABBA", k=1 → 4`（`"AABA"` 換一個 B）

## 解法探索

### 把「替換」翻譯成計數條件

對一個視窗，要把它變成全同字母，最省的做法是保留**出現最多的那個字母**，其餘全部替換。所需替換次數 = `視窗長度 − maxFreq`。

> [!key]
> 視窗合法 ⇔ `(r − l + 1) − maxFreq ≤ k`

這個條件對子區間具有單調性嗎？若 `[l..r]` 合法，縮小視窗時長度減 1，maxFreq 最多減 1，差值不增——子區間仍合法。所以可以套用 [[0003]] 的「最長合法視窗」模板。

### 解法一：標準滑動視窗，每次重算 maxFreq（核心解法）

字母只有 26 種，每次 `max(count)` 是 O(26)，整體 O(26n)。

```python solution title="滑動視窗 O(26·n)"
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        count = [0] * 26
        l = best = 0
        for r, ch in enumerate(s):
            count[ord(ch) - 65] += 1
            while (r - l + 1) - max(count) > k:
                count[ord(s[l]) - 65] -= 1
                l += 1
            best = max(best, r - l + 1)
        return best
```

### 解法二：不下修的 maxFreq（核心解法：常見但需理解的優化）

#### 思路推導

觀察：答案 = 視窗長度，而合法條件要求 `長度 ≤ maxFreq + k`。所以**答案要變大，maxFreq 必須變大**。

因此可以讓 `maxFreq` 只記錄「歷史最高頻次」，收縮時**不下修**：
- 若歷史 maxFreq 比視窗內實際最高頻次大，條件判斷會「過度寬鬆」，但此時視窗長度不會超過 `歷史 maxFreq + k`，也就是已經達成過的答案——不會產生**錯誤的更大答案**。
- 同時，視窗在違規時只左移一格（與右移同步），所以視窗長度**永不縮小**，保持在目前最佳答案。只有當新字元讓某字母頻次超越歷史 maxFreq 時，視窗才真正變長。

```python solution title="不縮小視窗 O(n)"
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        count = defaultdict(int)
        l = max_freq = 0
        for r, ch in enumerate(s):
            count[ch] += 1
            max_freq = max(max_freq, count[ch])   # 只增不減
            if (r - l + 1) - max_freq > k:        # if 而非 while：視窗整體平移
                count[s[l]] -= 1
                l += 1
        return len(s) - l                         # 視窗大小 = 曾達到的最大合法長度
```

#### 為什麼最後是 `len(s) − l`

視窗大小在每一步要嘛 +1（合法擴張）、要嘛不變（平移），從不縮小；所以結束時的視窗大小就是過程中出現過的最大合法長度。

> [!warn]
> 這個版本中，任一時刻的視窗**不一定**真的合法——它只是「最佳答案長度的佔位」。若題目要求回傳實際的子字串位置，需改用解法一或額外記錄。

#### 複雜度

時間 O(n)，空間 O(Σ)，Σ = 26。

### 補充思路：逐字母枚舉

固定目標字母 c，問題變成「最多把 k 個非 c 字元換掉的最長視窗」——這就是「視窗內最多 k 個 0」的經典題（LeetCode 1004）。對 26 個字母各做一次 O(n)。思路最直觀，也說明了為何 maxFreq 是關鍵：它等於自動挑選了最好的 c。

```python solution title="逐字母枚舉 O(26·n)"
class Solution:
    def characterReplacement(self, s: str, k: int) -> int:
        best = 0
        for c in sorted(set(s)):              # 固定「最後統一成」的字母 c
            l = others = 0                    # others：視窗中不是 c 的字元數（要被換掉的）
            for r, ch in enumerate(s):
                others += ch != c
                while others > k:             # 要換的超過 k 個：收縮
                    others -= s[l] != c
                    l += 1
                best = max(best, r - l + 1)
        return best
```

## 解法比較

| 解法 | 時間 | 視窗是否總是合法 | 重點 |
|---|---|---|---|
| 枚舉目標字母 | O(26n) | 是 | 化為「最多 k 個 0」 |
| 每次重算 max | O(26n) | 是 | 標準模板 |
| 不下修 maxFreq | O(n) | 否（但答案正確） | 答案只依賴 maxFreq 的歷史最大值 |

## 知識遷移

- **把操作次數轉成計數條件**：「最多改 k 次」→「視窗中需要改的元素 ≤ k」。LeetCode 1004（最多翻轉 k 個 0）、1208（成本預算內的最長子字串）同型。
- **不縮小視窗技巧**：只求最大長度時，可以讓視窗只增不減、違規時整體平移。適用於任何「最長合法視窗」題，但會失去「視窗即答案」的解釋性。
- **相關題目**：[[0003]]（同一模板）、[[0567]]（固定長度視窗的計數比對）、[[0076]]（最短視窗）。

```python test
s = Solution()
assert s.characterReplacement("ABAB", 2) == 4
assert s.characterReplacement("AABABBA", 1) == 4
assert s.characterReplacement("A", 0) == 1
assert s.characterReplacement("ABCDE", 1) == 2
assert s.characterReplacement("AAAA", 0) == 4
assert s.characterReplacement("ABBB", 2) == 4
import random
random.seed(9)
def brute(t, k):
    best = 0
    for i in range(len(t)):
        for j in range(i, len(t)):
            w = t[i:j+1]
            if len(w) - max(w.count(c) for c in set(w)) <= k:
                best = max(best, len(w))
    return best
for _ in range(250):
    t = "".join(random.choice("ABC") for _ in range(random.randint(1, 10)))
    k = random.randint(0, 3)
    assert s.characterReplacement(t, k) == brute(t, k), (t, k)
```
