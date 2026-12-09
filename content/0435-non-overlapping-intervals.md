---
summary: 最少刪除數 = 總數 − 最多能保留的不重疊區間數；保留最多的貪婪策略是「每次選結束最早的區間」，因為它為後面留下最多空間（交換論證）。
tags: [intervals, greedy, interval scheduling, exchange argument]
---

## 題目本質

移除最少數量的區間，使剩下的區間互不重疊。回傳要移除的數量。

- `1 ≤ n ≤ 10⁵`
- `[[1,2],[2,3],[3,4],[1,3]] → 1`（移除 [1,3]）；`[[1,2],[1,2],[1,2]] → 2`；`[[1,2],[2,3]] → 0`

> 注意：本題中端點相接（`[1,2]` 與 `[2,3]`）**不算**重疊，與 [[0056]] 不同。

## 解法探索

### 轉換目標

最少移除 ⇔ 最多保留。問題變成經典的**區間排程（interval scheduling）**：選出最多個互不重疊的區間。

### 該優先保留哪一個？

幾種直覺：
- 最短的？反例：`[1,5]`、`[5,10]`、`[4,6]`——最短的 `[4,6]` 擋住了另外兩個。
- 最早開始的？反例：`[1,100]` 擋住所有其他區間。
- **最早結束的**：✓

> [!key]
> 在所有區間中，結束最早的那個 x，一定可以被某個最優解包含。
> **交換論證**：取任一最優解，設其中結束最早的區間為 y。因為 x 是全域結束最早的，`end(x) ≤ end(y)`；把 y 換成 x，x 不會與最優解中其他區間重疊（它們都在 y 結束之後開始，而 x 結束得更早）。區間數不變，仍是最優解。
> 選了 x 之後，問題化為「在起點 ≥ end(x) 的區間中繼續選」——同樣的子問題。

### 解法一：按結束時間排序的貪婪（核心解法）

```python solution title="按終點排序 O(n log n)"
class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        intervals.sort(key=lambda x: x[1])
        kept = 0
        last_end = float("-inf")
        for a, b in intervals:
            if a >= last_end:                 # 不重疊（相接也可以）：保留
                kept += 1
                last_end = b
        return len(intervals) - kept
```

時間 O(n log n)，空間 O(1)（不計排序）。

### 解法二：按起點排序，衝突時丟掉結束較晚的（補充解法）

按起點排序後掃描；若目前區間與上一個保留的區間重疊，必須移除其中一個——**移除結束較晚的**（保留結束較早者，理由同上）。

```python solution title="按起點排序 + 衝突時保留較早結束者"
class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        intervals.sort()
        removed = 0
        prev_end = intervals[0][1]
        for a, b in intervals[1:]:
            if a < prev_end:                  # 重疊：移除一個
                removed += 1
                prev_end = min(prev_end, b)   # 保留結束較早的
            else:
                prev_end = b
        return removed
```

### 過渡：DP

按起點排序後，`dp[i]` = 以第 i 個區間為最後一個時最多能保留幾個，`dp[i] = 1 + max(dp[j] : end[j] ≤ start[i])`。O(n²)，或配合二分 O(n log n)。這是「**加權**區間排程」（每個區間有權重）的正確做法——貪婪只在權重都相同時成立。

## 解法比較

| 解法 | 時間 | 適用 |
|---|---|---|
| 按終點貪婪 | O(n log n) | 無權重，標準解 |
| 按起點 + 衝突處理 | O(n log n) | 同上，另一種實作 |
| DP | O(n²) / O(n log n) | 有權重的區間排程 |

## 知識遷移

- **區間排程 = 按結束時間貪婪**：
  - 用最少數量的箭引爆氣球（LeetCode 452）：答案 = 最多不重疊區間數（端點相接算重疊）。
  - 最多可參加的會議數、最長數對鏈（LeetCode 646）。
- **交換論證**是證明貪婪正確性的標準工具：證明「把最優解中的某個選擇換成貪婪的選擇，不會更差」。
- **相關題目**：[[0056]]（按起點排序合併）、[[0252]]、[[0253]]、[[0846]]（另一種「極端元素沒有選擇」的貪婪）。

```python test
s = Solution()
assert s.eraseOverlapIntervals([[1,2],[2,3],[3,4],[1,3]]) == 1
assert s.eraseOverlapIntervals([[1,2],[1,2],[1,2]]) == 2
assert s.eraseOverlapIntervals([[1,2],[2,3]]) == 0
assert s.eraseOverlapIntervals([[1,100],[11,22],[1,11],[2,12]]) == 2
assert s.eraseOverlapIntervals([[0,2],[1,3],[2,4],[3,5],[4,6]]) == 2
random.seed(239)
for _ in range(200):
    iv = []
    for _ in range(random.randint(1, 8)):
        a = random.randint(0, 10); iv.append([a, a + random.randint(1, 4)])
    best = 0
    for mask in range(1 << len(iv)):
        sel = sorted(iv[i] for i in range(len(iv)) if mask >> i & 1)
        if all(sel[i][1] <= sel[i+1][0] for i in range(len(sel) - 1)):
            best = max(best, len(sel))
    assert s.eraseOverlapIntervals([x[:] for x in iv]) == len(iv) - best
```
