---
summary: 瓶頸是出現最多次的任務：它們之間至少隔 n 格，形成 (maxCnt−1) 個長度 n+1 的框架，再加上最後一排的同頻任務數；若任務夠多能填滿空格，答案就是任務總數。
tags: [greedy, math, heap, simulation]
---

## 題目本質

CPU 要執行一組任務（大寫字母表示類型），每個時間單位執行一個任務或閒置。**相同類型的兩個任務之間至少要間隔 n 個時間單位**。求完成所有任務的最少時間。

- `1 ≤ len(tasks) ≤ 10⁴`，`0 ≤ n ≤ 100`
- `tasks=["A","A","A","B","B","B"], n=2 → 8`（`A B _ A B _ A B`）
- `tasks=["A","C","A","B","D","B"], n=1 → 6`（不需閒置）
- `tasks=["A","A","A","B","B","B"], n=3 → 10`（`A B _ _ A B _ _ A B`）

## 解法探索

### 什麼造成閒置

只有一種原因：**剩下的任務都在冷卻中**。任務種類越集中，越容易被迫閒置。出現次數最多的任務 A（次數 `maxCnt`）是瓶頸：它的每兩次執行之間至少隔 n 格。

### 解法一：數學公式（核心解法）

#### 思路推導

先只安排最多次的任務 A，它決定了一個「框架」：

```diagram title="maxCnt = 3, n = 2"
A _ _ | A _ _ | A
└ n+1 ┘ └ n+1 ┘  最後一排只有 A
```

共 `maxCnt − 1` 個完整區塊（每塊長 n+1），加上最後一排。若有其他任務也出現 `maxCnt` 次（設共有 `numMax` 種），它們也必須出現在最後一排：

> `frame = (maxCnt − 1) × (n + 1) + numMax`

其他次數較少的任務可以填入框架中的空格——它們每種最多 `maxCnt − 1` 次，放在不同區塊的相同相對位置上，自然滿足間隔。

**但如果任務多到空格不夠填呢？** 此時可以把區塊**加寬**，不需要任何閒置，答案就是任務總數。所以：

> [!key]
> `答案 = max(len(tasks), (maxCnt − 1) × (n + 1) + numMax)`

```python solution title="公式 O(N)"
class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        cnt = Counter(tasks).values()
        max_cnt = max(cnt)
        num_max = sum(1 for c in cnt if c == max_cnt)
        return max(len(tasks), (max_cnt - 1) * (n + 1) + num_max)
```

#### 為什麼這是下界、也是可達的

- **下界**：A 必須執行 maxCnt 次、兩兩間隔 ≥ n，所以從第一個 A 到最後一個 A 至少 `(maxCnt−1)(n+1)+1` 格；其餘同頻任務的最後一次必須在最後一個 A 所在的那排或之後，因此再加 `numMax − 1`。另外顯然至少要 `len(tasks)` 格。
- **可達**：依「次數由多到少，按行填入各區塊」的方式構造，若空格不夠就加寬區塊，即可達到上述值。

時間 O(N)，空間 O(1)（最多 26 種任務）。

### 解法二：最大堆積 + 冷卻佇列模擬（核心解法：可推廣）

#### 思路推導

貪婪策略：每個時間點，在**目前可執行**的任務中選**剩餘次數最多**的。直覺是越多的任務越容易成為後期的瓶頸，應盡早消化。

- 最大堆積：可執行的任務（剩餘次數）。
- 冷卻佇列：`(剩餘次數, 可再執行的時間)`，依時間先後排列。

```python solution title="堆積 + 冷卻佇列模擬"
class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        heap = [-c for c in Counter(tasks).values()]
        heapq.heapify(heap)
        cooldown = deque()                       # (剩餘次數的負值, 可再執行的時間)
        time = 0
        while heap or cooldown:
            time += 1
            if heap:
                c = heapq.heappop(heap) + 1      # 執行一次（負值加一）
                if c:
                    cooldown.append((c, time + n))
            else:
                time = cooldown[0][1]            # 無事可做：直接跳到最早解凍的時間
            if cooldown and cooldown[0][1] == time:
                heapq.heappush(heap, cooldown.popleft()[0])
        return time
```

**跳過閒置**：堆積為空時直接把時間快轉到下一個任務解凍的時刻，避免逐格模擬大量閒置時間。

時間 O(N log 26) = O(N)，空間 O(26)。

模擬法的價值：當題目加入其他約束（例如要輸出實際排程、或不同任務有不同冷卻時間），公式不再適用，模擬框架仍然可用。

## 解法比較

| 解法 | 時間 | 能輸出排程 | 推廣性 |
|---|---|---|---|
| 公式 | O(N) | 否 | 需重新推導 |
| 堆積模擬 | O(N log k) | 是 | 高 |

## 知識遷移

- **找出瓶頸資源**：許多排程問題的答案由「最受限的那個」決定，下界通常也很容易構造。
- **貪婪 + 堆積**：每次選剩餘最多的——重組字串使相鄰不同（LeetCode 767，即 n = 1 且不能閒置）、距離 k 的重排字串（LeetCode 358）。
- **事件模擬中的時間快轉**：與 [[0743]] Dijkstra、[[1851]] 依時間/端點處理事件的方式類似。
- **相關題目**：[[0347]]（頻率計數）、[[1046]]（堆積模擬）、[[0846]]（以頻率為核心的貪婪）。

```python test
s = Solution()
assert s.leastInterval(["A","A","A","B","B","B"], 2) == 8
assert s.leastInterval(["A","C","A","B","D","B"], 1) == 6
assert s.leastInterval(["A","A","A","B","B","B"], 3) == 10
assert s.leastInterval(["A","A","A","B","B","B"], 0) == 6
assert s.leastInterval(["A","A","A","A","A","A","B","C","D","E","F","G"], 2) == 16
assert s.leastInterval(["A"], 5) == 1
random.seed(73)
def brute(tasks, n):                                   # 精確 BFS（小資料）：狀態 = (剩餘次數, 各任務剩餘冷卻)
    cnt = tuple(sorted(Counter(tasks).items()))
    keys = [k for k, _ in cnt]
    start = (tuple(c for _, c in cnt), tuple(0 for _ in cnt))
    from collections import deque as dq
    q, seen = dq([(start, 0)]), {start}
    while q:
        (rem, cd), t = q.popleft()
        if not any(rem): return t
        nxt = []
        for i in range(len(keys)):
            if rem[i] and cd[i] == 0:
                r2 = list(rem); r2[i] -= 1
                c2 = [max(0, c - 1) for c in cd]; c2[i] = n
                nxt.append((tuple(r2), tuple(c2)))
        nxt.append((rem, tuple(max(0, c - 1) for c in cd)))
        for st in nxt:
            if st not in seen: seen.add(st); q.append((st, t + 1))
for _ in range(60):
    tasks = [random.choice("ABC") for _ in range(random.randint(1, 7))]
    n = random.randint(0, 3)
    assert s.leastInterval(tasks, n) == brute(tasks, n), (tasks, n)
```
