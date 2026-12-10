---
summary: 「s2 含 s1 的排列」⇔「s2 有長度 |s1| 的視窗與 s1 頻率相同」；固定長度視窗每次只變兩個字元，用 matches 計數把比較降到 O(1)。
tags: [sliding window, fixed size, counting]
---

## 題目本質

判斷 `s2` 是否包含 `s1` 的某個排列作為**連續子字串**。

- `1 ≤ len(s1), len(s2) ≤ 10⁴`，只含小寫字母
- `s1="ab", s2="eidbaooo" → True`（含 `"ba"`）；`s1="ab", s2="eidboaoo" → False`

## 解法探索

### 兩個轉化

1. 「是 s1 的排列」⇔「與 s1 是異位詞」⇔「字元頻率相同」（[[0242]]）。
2. 排列長度必為 `m = len(s1)`，所以只需檢查 s2 中所有**長度 m 的視窗**——這是**固定長度**滑動視窗。

每個視窗都重新計數要 O(m)，總計 O(n·m)。但相鄰視窗只差兩個字元：**移入一個、移出一個**。增量更新頻率表是 O(1)，比較兩張 26 格的表是 O(26)，總計 O(26·n)。

再進一步：能否讓「比較」也變成 O(1)？

### 解法一：固定視窗 + 比較頻率表（核心解法）

```python solution title="固定視窗 O(26·n)"
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False
        need, win = [0] * 26, [0] * 26
        for i in range(m):
            need[ord(s1[i]) - 97] += 1
            win[ord(s2[i]) - 97] += 1
        if need == win:
            return True
        for r in range(m, n):
            win[ord(s2[r]) - 97] += 1          # 移入
            win[ord(s2[r - m]) - 97] -= 1      # 移出
            if need == win:
                return True
        return False
```

### 解法二：matches 計數（核心解法：O(1) 比較）

#### 思路推導

維護 `matches` = 26 個字母中「視窗頻率 == 目標頻率」的字母數。`matches == 26` ⇔ 視窗是排列。

每次移入/移出只改變**一個字母**的計數，只會影響那個字母的匹配狀態：
- 變動前相等、變動後不等 → `matches −= 1`
- 變動前不等、變動後相等 → `matches += 1`

```python solution title="matches 計數 O(n)"
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        m, n = len(s1), len(s2)
        if m > n:
            return False
        need, win = [0] * 26, [0] * 26
        for i in range(m):
            need[ord(s1[i]) - 97] += 1
            win[ord(s2[i]) - 97] += 1
        matches = sum(need[i] == win[i] for i in range(26))

        def update(idx, delta):
            nonlocal matches
            if win[idx] == need[idx]:
                matches -= 1                   # 原本相等，即將被破壞
            win[idx] += delta
            if win[idx] == need[idx]:
                matches += 1                   # 變動後恢復相等

        for r in range(m, n):
            if matches == 26:
                return True
            update(ord(s2[r]) - 97, 1)
            update(ord(s2[r - m]) - 97, -1)
        return matches == 26
```

**實作陷阱**：移入與移出可能是**同一個字母**；用上面的 `update` 依序處理兩次，每次都正確維護 matches，不需特判。

#### 複雜度

時間 O(m + n)（加上一次 O(26) 初始化），空間 O(26)。

### 補充：可變視窗寫法

也可以用「只要某字元在視窗中超量就收縮左端」的可變視窗：視窗中每個字元都不超過需求、且長度恰為 m 時就是排列。這個寫法把本題接到 [[0076]] 的框架上。

```python solution title="可變視窗：超量就收縮"
class Solution:
    def checkInclusion(self, s1: str, s2: str) -> bool:
        need = Counter(s1)
        window = Counter()
        l = 0
        for r, ch in enumerate(s2):
            window[ch] += 1
            while window[ch] > need[ch]:      # ch 超量：收縮到不超量為止
                window[s2[l]] -= 1
                l += 1
            if r - l + 1 == len(s1):          # 沒有字元超量、長度又恰為 m → 恰好是排列
                return True
        return False
```

## 解法比較

| 解法 | 每步成本 | 總時間 | 備註 |
|---|---|---|---|
| 每個視窗重算 | O(m) | O(n·m) | 過渡解法 |
| 增量 + 比較整表 | O(26) | O(26n) | 最直觀、Python 中整表比較很快 |
| matches 計數 | O(1) | O(n) | 字元集大時優勢明顯 |

## 知識遷移

**固定長度視窗模板**：先建立第一個視窗，之後每步「加右、減左、檢查」。

**matches 技巧**：當「合法條件」是多個子條件同時成立時，維護「已滿足的子條件數」，每次只更新受影響的那一個。[[0076]] 的 `have/need` 是同一技巧（只計需要的字元）。

**相關題目**
- 找出所有異位詞的起始位置（LeetCode 438）：本題不提早回傳，改為收集所有位置。
- [[0242]]：頻率比較的基礎。
- [[0076]]：視窗只需「覆蓋」目標，不需「恰好等於」，且求最短。
- [[0239]]：固定長度視窗中維護最大值，需要單調佇列。

```python test
s = Solution()
assert s.checkInclusion("ab", "eidbaooo") is True
assert s.checkInclusion("ab", "eidboaoo") is False
assert s.checkInclusion("adc", "dcda") is True
assert s.checkInclusion("abc", "ab") is False
assert s.checkInclusion("a", "a") is True
assert s.checkInclusion("hello", "ooolleoooleh") is False
import random, itertools
random.seed(8)
for _ in range(200):
    a = "".join(random.choice("abc") for _ in range(random.randint(1, 3)))
    b = "".join(random.choice("abc") for _ in range(random.randint(1, 8)))
    exp = any(sorted(b[i:i+len(a)]) == sorted(a) for i in range(len(b) - len(a) + 1))
    assert s.checkInclusion(a, b) == exp, (a, b)
```
