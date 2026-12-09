---
summary: 查詢點 p 與某個點 d 若構成正方形的對角線（|dx| = |dy| ≠ 0），另外兩個頂點就被唯一確定；枚舉所有已見過的點當對角點，用計數表相乘即得方法數。
tags: [design, hash map, counting, geometry]
---

## 題目本質

設計 `DetectSquares`：

- `add(point)`：加入一個點（**允許重複**，重複的點視為不同的點）。
- `count(point)`：以查詢點為一個頂點，計算能和已加入的三個點組成**軸對齊、面積為正**的正方形的方法數。

限制：座標 `0..1000`；最多 3000 次呼叫。

範例：`add([3,10]), add([11,2]), add([3,2])`；`count([11,10]) → 1`；`count([14,8]) → 0`；`add([11,2])`；`count([11,10]) → 2`（[11,2] 有兩個）。

## 解法探索

### 一個正方形由什麼決定

軸對齊正方形的四個頂點是 `(x₁, y₁), (x₁, y₂), (x₂, y₁), (x₂, y₂)`，且 `|x₁ − x₂| = |y₁ − y₂| > 0`。

給定查詢點 `p = (px, py)`，枚舉另外三個頂點太慢。但：

> [!key]
> 若知道 p 的**對角**頂點 `d = (dx, dy)`，正方形就完全確定，另外兩個頂點是 `(px, dy)` 和 `(dx, py)`。
> 條件：`|px − dx| == |py − dy| ≠ 0`。
> 方法數 = `count[d] × count[(px, dy)] × count[(dx, py)]`（重複的點各自算一種）。

所以只要**枚舉所有不同的已加入點當作對角點**，每個 O(1) 計算，再加總。

### 解法一：計數表 + 枚舉對角點（核心解法）

```python solution title="枚舉對角點"
class DetectSquares:
    def __init__(self):
        self.cnt = Counter()                       # (x, y) -> 出現次數

    def add(self, point: List[int]) -> None:
        self.cnt[tuple(point)] += 1

    def count(self, point: List[int]) -> int:
        px, py = point
        total = 0
        for (dx, dy), c in self.cnt.items():
            if abs(px - dx) != abs(py - dy) or px == dx:
                continue                           # 不是正方形的對角，或面積為 0
            total += c * self.cnt.get((px, dy), 0) * self.cnt.get((dx, py), 0)
        return total
```

**使用 `.get` 而非 `self.cnt[...]`**：Counter 的 `[]` 對不存在的鍵回傳 0，但在迭代 `items()` 的過程中不會新增鍵——不過用 `get` 語意更明確，也避免任何意外修改。

時間：`add` O(1)；`count` O(P)，P 為不同點的數量（最多 3000）。空間 O(P)。

### 解法二：依 x 座標分組，只枚舉同一行的點（補充解法）

正方形的一條邊必須與查詢點同一個 x 座標。只枚舉「x = px 的點」作為與 p 同一條垂直邊的頂點 `(px, y)`，邊長 `L = |y − py|`，另外兩點在 `px ± L`（兩個方向都要檢查）。

```python solution title="同一行枚舉"
class DetectSquares:
    def __init__(self):
        self.cnt = Counter()
        self.ys_at_x = defaultdict(Counter)        # x -> {y: 次數}

    def add(self, point: List[int]) -> None:
        x, y = point
        self.cnt[(x, y)] += 1
        self.ys_at_x[x][y] += 1

    def count(self, point: List[int]) -> int:
        px, py = point
        total = 0
        for y, c in self.ys_at_x[px].items():
            L = y - py
            if L == 0:
                continue
            for x2 in (px - L, px + L):            # 正方形在左邊或右邊
                total += c * self.cnt.get((x2, py), 0) * self.cnt.get((x2, y), 0)
        return total
```

當點分散在許多不同的 x 座標時，這個版本只看一行，實際上更快。

## 解法比較

| 枚舉對象 | 每次 count | 適用 |
|---|---|---|
| 所有不同的點（對角） | O(P) | 簡單 |
| 同一 x 的點（鄰邊） | O(該行點數) | 點分散時更快 |

## 知識遷移

- **固定部分資訊後其餘被唯一確定**：對角點決定正方形；[[0001]] 中固定一個數後另一個數被確定。設計列舉時，找出「最少需要枚舉多少個自由度」。
- **計數表處理重複**：方法數 = 各頂點次數的乘積。
- 最小面積矩形（LeetCode 939）：同樣枚舉對角線，用集合檢查另外兩點。
- **相關題目**：[[0001]]、[[0036]]（座標鍵）、[[0049]]（雜湊分組）。

```python test
d = DetectSquares()
d.add([3,10]); d.add([11,2]); d.add([3,2])
assert d.count([11,10]) == 1
assert d.count([14,8]) == 0
d.add([11,2])
assert d.count([11,10]) == 2
d2 = DetectSquares()
for p in ([0,0],[0,1],[1,0],[1,1],[1,1]):
    d2.add(p)
assert d2.count([0,0]) == 2
assert d2.count([1,1]) == 1
assert d2.count([5,5]) == 0
d3 = DetectSquares(); d3.add([5,5]); assert d3.count([5,5]) == 0
random.seed(277)
for _ in range(20):
    d4 = DetectSquares(); pts = []
    for _ in range(25):
        p = [random.randint(0, 4), random.randint(0, 4)]; d4.add(p); pts.append(tuple(p))
    for _ in range(10):
        q = (random.randint(0, 4), random.randint(0, 4)); exp = 0
        for i in range(len(pts)):
            for j in range(len(pts)):
                for k in range(len(pts)):
                    if len({i, j, k}) < 3: continue
                    a, b, c = pts[i], pts[j], pts[k]
                    # a 與 q 同 x、b 與 q 同 y、c 為對角
                    if a[0] == q[0] and b[1] == q[1] and c == (b[0], a[1]) and abs(a[1] - q[1]) == abs(b[0] - q[0]) != 0:
                        exp += 1
        assert d4.count(list(q)) == exp
```
