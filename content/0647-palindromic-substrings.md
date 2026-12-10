---
summary: 每個中心向外擴展時，每多擴一層就多一個回文子字串；把 2n−1 個中心的擴展次數加總即為答案。區間 DP 的 True 格數也是答案。
tags: [palindrome, expand around center, interval DP, counting]
---

## 題目本質

計算字串 `s` 中**回文子字串**的數量。起訖位置不同的子字串即使內容相同也分別計數。

- `1 ≤ len(s) ≤ 1000`，小寫字母
- `"abc" → 3`（a、b、c）；`"aaa" → 6`（a, a, a, aa, aa, aaa）

## 解法探索

### 與 [[0005]] 的關係

同樣的結構（回文由中心往外包），只是答案從「最長的那一個」變成「總共有幾個」。

> [!key]
> 從一個中心往外擴展時，**每一次成功的擴展都對應一個不同的回文子字串**（起訖位置不同）。所以答案 = 所有 2n−1 個中心的成功擴展次數總和。

每個回文子字串恰有一個中心，所以不會重複計數，也不會遺漏。

### 解法一：中心擴展計數（核心解法）

```python solution title="中心擴展 O(n²) / O(1)"
class Solution:
    def countSubstrings(self, s: str) -> int:
        n = len(s)
        count = 0
        for center in range(2 * n - 1):
            l = center // 2                    # 統一處理奇偶中心
            r = l + center % 2                 # 偶數 center：字元中心；奇數：兩字元之間
            while l >= 0 and r < n and s[l] == s[r]:
                count += 1
                l -= 1
                r += 1
        return count
```

用一個 `center ∈ [0, 2n−2]` 統一表示兩種中心：`center` 為偶數時 `l = r`（字元中心），為奇數時 `r = l + 1`（間隙中心）。

時間 O(n²)，空間 O(1)。

### 解法二：區間 DP（補充解法）

```python solution title="區間 DP"
class Solution:
    def countSubstrings(self, s: str) -> int:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        count = 0
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):
                    pal[i][j] = True
                    count += 1
        return count
```

時間 O(n²)，空間 O(n²)。

### 補充：Manacher

Manacher 演算法求出每個中心的最大回文半徑 `p[i]` 後，以該中心為中心的回文數就是 `⌈p[i]/2⌉`（依插入分隔符的方式而定），O(n) 總計。

```python solution title="Manacher 計數 O(n)"
class Solution:
    def countSubstrings(self, s: str) -> int:
        t = "#" + "#".join(s) + "#"
        n = len(t)
        p = [0] * n                           # p[i]：以 t[i] 為中心的最大回文半徑
        center = right = 0
        for i in range(n):
            if i < right:
                p[i] = min(right - i, p[2 * center - i])    # 鏡像下界
            while i - p[i] - 1 >= 0 and i + p[i] + 1 < n and t[i - p[i] - 1] == t[i + p[i] + 1]:
                p[i] += 1
            if i + p[i] > right:
                center, right = i, i + p[i]
        return sum((r + 1) // 2 for r in p)   # 半徑 r 的中心貢獻 ⌈r/2⌉ 個回文
```

## 解法比較

| 解法 | 時間 | 空間 |
|---|---|---|
| 枚舉 + 檢查 | O(n³) | O(1) |
| 中心擴展 | O(n²) | O(1) |
| 區間 DP | O(n²) | O(n²) |
| Manacher | O(n) | O(n) |

## 知識遷移

- **「最佳值」與「計數」常共用同一個列舉框架**，只是聚合方式不同（max vs. sum）。[[0005]] ↔ 本題；[[0322]] ↔ [[0518]]。
- **列舉的唯一性**：計數時，列舉方式必須讓每個物件恰好被數到一次——這裡由「唯一中心」保證。
- **相關題目**：[[0005]]、[[0131]]、[[0125]]。

```python test
s = Solution()
assert s.countSubstrings("abc") == 3
assert s.countSubstrings("aaa") == 6
assert s.countSubstrings("a") == 1
assert s.countSubstrings("abba") == 6
random.seed(127)
for _ in range(200):
    t = "".join(random.choice("ab") for _ in range(random.randint(1, 12)))
    exp = sum(1 for i in range(len(t)) for j in range(i + 1, len(t) + 1) if t[i:j] == t[i:j][::-1])
    assert s.countSubstrings(t) == exp
```
