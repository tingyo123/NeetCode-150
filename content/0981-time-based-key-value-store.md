---
summary: 每個 key 的 set 時間戳嚴格遞增，所以 append 就自動有序；get 是「≤ timestamp 的最後一個」＝ upper bound − 1。
tags: [binary search, hash map, design, upper bound]
---

## 題目本質

設計 `TimeMap`：

- `set(key, value, timestamp)`：在時間 `timestamp` 記錄 `key → value`。
- `get(key, timestamp)`：回傳該 key 在 **`timestamp_prev ≤ timestamp`** 的紀錄中，`timestamp_prev` 最大者的 value；沒有則回傳 `""`。

限制：
- 同一個 key 的 `set` 呼叫，**timestamp 嚴格遞增**（題目保證）。
- 最多 2×10⁵ 次呼叫；`1 ≤ timestamp ≤ 10⁷`。

範例：`set("foo","bar",1)`；`get("foo",1) → "bar"`；`get("foo",3) → "bar"`；`set("foo","bar2",4)`；`get("foo",4) → "bar2"`；`get("foo",5) → "bar2"`。

## 解法探索

### 拆成兩層

1. 依 key 分開 → 雜湊表 `key → 該 key 的歷史紀錄`。
2. 在單一 key 的歷史中，找「時間 ≤ t 的最後一筆」。

第二層是核心。若每次線性掃描，最壞 O(n)；總計 O(n²)，2×10⁵ 次呼叫會超時。

### 題目送的禮物：時間戳遞增

因為同一 key 的 timestamp 嚴格遞增，**append 到串列尾端，串列就自動按時間排序**——不需要任何平衡樹或排序。於是 get 就是有序陣列上的二分搜尋：

> [!key]
> 「≤ t 的最後一個」＝「第一個 > t 的位置」減一 ＝ `bisect_right(times, t) − 1`。

### 解法一：雜湊表 + 兩個平行陣列 + 二分（核心解法）

```python solution title="雜湊 + bisect"
class TimeMap:
    def __init__(self):
        self.times = defaultdict(list)    # key -> [t1, t2, ...]（遞增）
        self.values = defaultdict(list)   # key -> [v1, v2, ...]

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.times[key].append(timestamp)  # 題目保證遞增，append 即有序
        self.values[key].append(value)

    def get(self, key: str, timestamp: int) -> str:
        ts = self.times.get(key)
        if not ts:
            return ""
        i = bisect_right(ts, timestamp) - 1     # 最後一個 <= timestamp
        return self.values[key][i] if i >= 0 else ""
```

**為何用兩個平行陣列？** 若存 `(timestamp, value)` 元組並對它做 `bisect`，需要構造比較用的元組（例如 `(timestamp, chr(127))`）讓 value 不影響比較，容易出錯。Python 3.10+ 的 `bisect` 支援 `key=` 參數也可解決，但平行陣列最清楚。

### 解法二：手寫二分（面試常見要求）

```python solution title="手寫 upper bound"
class TimeMap:
    def __init__(self):
        self.store = defaultdict(list)     # key -> [(timestamp, value)]

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.store[key].append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        arr = self.store.get(key, [])
        l, r = 0, len(arr)                 # 找第一個 time > timestamp
        while l < r:
            m = (l + r) // 2
            if arr[m][0] <= timestamp:
                l = m + 1
            else:
                r = m
        return arr[l - 1][1] if l > 0 else ""
```

### 複雜度

- `set`：O(1) 攤銷。
- `get`：O(log k)，k 為該 key 的紀錄數。
- 空間：O(總 set 次數)。

## 解法比較

| 設計 | set | get | 前提 |
|---|---|---|---|
| 雜湊 + 串列線性掃描 | O(1) | O(k) | 無 |
| 雜湊 + 串列二分 | O(1) | O(log k) | 時間戳遞增 |
| 雜湊 + 平衡樹 / SortedList | O(log k) | O(log k) | 時間戳可亂序 |

**若時間戳不保證遞增**，append 不再保持有序，需要 `sortedcontainers.SortedList` 或平衡樹（LeetCode 環境中可用 `SortedList`）。這說明了題目條件如何決定資料結構。

## 知識遷移

- **lower/upper bound 對照表**：
  - 第一個 `≥ t`：`bisect_left`
  - 第一個 `> t`：`bisect_right`
  - 最後一個 `≤ t`：`bisect_right − 1`
  - 最後一個 `< t`：`bisect_left − 1`
- **版本化資料（MVCC）**：資料庫的多版本並行控制、Git 的歷史查詢都是「依時間戳查詢當時的版本」，本題是其最小模型。
- **相關題目**：[[0704]]（二分模板）、[[0146]]（雜湊 + 輔助結構的設計題）、[[0355]]（依時間排序的設計題）、「快照陣列」（LeetCode 1146，同一模式）。

```python test
tm = TimeMap()
tm.set("foo", "bar", 1)
assert tm.get("foo", 1) == "bar"
assert tm.get("foo", 3) == "bar"
tm.set("foo", "bar2", 4)
assert tm.get("foo", 4) == "bar2"
assert tm.get("foo", 5) == "bar2"
assert tm.get("foo", 0) == ""
assert tm.get("nope", 10) == ""
tm2 = TimeMap()
tm2.set("love", "high", 10); tm2.set("love", "low", 20)
assert [tm2.get("love", t) for t in (5, 10, 15, 20, 25)] == ["", "high", "high", "low", "low"]
```
