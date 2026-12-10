---
summary: 右端擴張直到「覆蓋」，再收縮左端直到剛好不覆蓋——每個右端對應的最短覆蓋視窗都被檢查到；用 have/need 計數讓覆蓋判斷 O(1)。
tags: [sliding window, shortest window, counting]
---

## 題目本質

給定字串 `s` 與 `t`，回傳 `s` 中**包含 `t` 所有字元（含重複次數）**的最短子字串；不存在則回傳 `""`。保證答案唯一。

- `1 ≤ m = len(s), n = len(t) ≤ 10⁵`，大小寫英文字母
- `s="ADOBECODEBANC", t="ABC" → "BANC"`
- `s="a", t="aa" → ""`（`t` 需要兩個 a）
- 進階：O(m + n)

## 解法探索

### 「覆蓋」的單調性

視窗 `s[l..r]` 「覆蓋」t 的意思是：對每個字元 c，`視窗中 c 的數量 ≥ t 中 c 的數量`。

> [!key]
> 若 `[l..r]` 覆蓋 t，則任何包含它的更大視窗也覆蓋 t（加字元只會讓數量增加）。

這與 [[0003]] 的方向**相反**：那裡合法性對「子區間」保持，所以求最長；這裡合法性對「超區間」保持，所以求最短。對應的模板是：

- 右端擴張，直到視窗覆蓋；
- 此時**收縮左端**，盡可能縮短，同時保持覆蓋，每次收縮都記錄答案；
- 一旦不再覆蓋，回到擴張右端。

### 為什麼不會錯過答案

設最佳答案為 `[L*, R*]`。當 r 第一次到達 R* 時，視窗必然覆蓋（`[l..R*]` 包含 `[L*..R*]`，因為 l 不可能已超過 L*——l 只在視窗仍覆蓋時才右移，若 l > L*，則在 r < R* 時就有某個 `[l'..r]` 覆蓋且 ⊂ `[L*..R*]`，與最短矛盾）。之後收縮 l 至 L* 時記錄到答案。

### 快速判斷「是否覆蓋」

每次比較兩張頻率表要 O(Σ)，Σ = 52。可以借用 [[0567]] 的 matches 技巧：

- `need[c]`：t 中 c 的數量；`required` = t 中不同字元數。
- `formed`：視窗中**已滿足**（數量 ≥ need）的不同字元數。
- 字元 c 的數量剛好**達到** `need[c]` 時 `formed += 1`；剛好**跌破**時 `formed −= 1`。
- `formed == required` ⇔ 覆蓋。

### 解法一：滑動視窗 + formed 計數（核心解法）

```python solution title="最短覆蓋視窗 O(m + n)"
class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        required = len(need)
        window = defaultdict(int)
        formed = 0
        best_len, best_l = float("inf"), 0
        l = 0
        for r, ch in enumerate(s):
            window[ch] += 1
            if ch in need and window[ch] == need[ch]:     # 剛好達標
                formed += 1
            while formed == required:                      # 已覆蓋：盡量收縮
                if r - l + 1 < best_len:
                    best_len, best_l = r - l + 1, l
                out = s[l]
                window[out] -= 1
                if out in need and window[out] < need[out]:   # 剛好跌破
                    formed -= 1
                l += 1
        return "" if best_len == float("inf") else s[best_l: best_l + best_len]
```

**實作陷阱**
- 用 `==` 判斷「剛好達標」，而不是 `>=`：否則同一字元超量時會重複 `formed += 1`。
- 記錄答案要在收縮**之前**（此時視窗仍覆蓋）。
- 記錄起點與長度，最後再切片——在迴圈內反覆切片會造成 O(m²) 的字串複製。

#### 複雜度

時間 O(m + n)：每個字元被 r 經過一次、被 l 經過最多一次。空間 O(Σ)。

### 補充：過濾後的視窗（常數優化）

若 s 中大量字元不在 t 裡，可以先建立 `filtered = [(i, ch) for i, ch in enumerate(s) if ch in need]`，在這個較短的序列上滑動，用原索引計算長度。漸近複雜度不變，但當 |filtered| ≪ |s| 時明顯更快。

```python solution title="只在相關字元上滑動"
class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        filtered = [(i, ch) for i, ch in enumerate(s) if ch in need]   # 只保留 t 裡有的字元與原索引
        window = Counter()
        missing = len(t)                      # 還缺幾個字元才覆蓋 t
        best = (inf, 0, 0)                    # (長度, 起點, 終點)
        l = 0
        for end, ch in filtered:
            window[ch] += 1
            if window[ch] <= need[ch]:
                missing -= 1
            while missing == 0:               # 已覆蓋：記錄後收縮左端
                start, lch = filtered[l]
                if end - start + 1 < best[0]:
                    best = (end - start + 1, start, end)
                window[lch] -= 1
                if window[lch] < need[lch]:
                    missing += 1
                l += 1
        return "" if best[0] == inf else s[best[1]:best[2] + 1]
```

## 解法比較

| 解法 | 時間 | 備註 |
|---|---|---|
| 枚舉所有子字串 | O(m² · Σ) | 過渡思路 |
| 視窗 + 每次比較整表 | O(m · Σ) | 可行但較慢 |
| 視窗 + formed 計數 | O(m + n) | 標準答案 |
| 過濾後的視窗 | O(m + n) | 稀疏時更快 |

## 知識遷移

**最短合法視窗模板**

```python title="最短合法視窗模板"
l = 0
for r in range(n):
    add(a[r])
    while valid():           # 合法就收縮，邊收縮邊記錄
        best = min(best, r - l + 1)
        remove(a[l]); l += 1
```

與「最長合法視窗」（[[0003]]）的對照：最長是在**違規時**收縮、收縮後記錄；最短是在**合法時**收縮、收縮前記錄。判斷用哪個，看合法性對「子區間」還是「超區間」保持。

**相關題目**
- [[0567]]：覆蓋 + 長度恰好等於 |t| → 固定視窗。
- [[0424]]、[[0003]]：最長合法視窗。
- 「和 ≥ target 的最短子陣列」（LeetCode 209，正數陣列）：同一模板，合法性 = 視窗和 ≥ target。若含負數，單調性破壞，需改用前綴和 + 單調佇列。

```python test
s = Solution()
assert s.minWindow("ADOBECODEBANC", "ABC") == "BANC"
assert s.minWindow("a", "a") == "a"
assert s.minWindow("a", "aa") == ""
assert s.minWindow("ab", "b") == "b"
assert s.minWindow("aaflslflsldkalskaaa", "aaa") == "aaa"
assert s.minWindow("cabwefgewcwaefgcf", "cae") == "cwae"
import random
random.seed(6)
def brute(S, T):
    need = Counter(T); best = ""
    for i in range(len(S)):
        for j in range(i, len(S)):
            w = Counter(S[i:j+1])
            if all(w[c] >= k for c, k in need.items()):
                if not best or j - i + 1 < len(best):
                    best = S[i:j+1]
                break
    return best
for _ in range(300):
    S = "".join(random.choice("abc") for _ in range(random.randint(1, 10)))
    T = "".join(random.choice("abc") for _ in range(random.randint(1, 3)))
    r = s.minWindow(S, T); b = brute(S, T)
    assert len(r) == len(b), (S, T, r, b)
    if b:
        w = Counter(r); assert all(w[c] >= k for c, k in Counter(T).items()) and r in S
```
