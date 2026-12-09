---
summary: 中位數由「把兩陣列一起切成左右兩半、且左半最大 ≤ 右半最小」的切法決定；只需在較短陣列上二分切點，另一陣列的切點由總數推出。
tags: [binary search, partition, k-th element]
---

## 題目本質

兩個已排序陣列 `nums1`（長 m）與 `nums2`（長 n），回傳合併後的中位數，要求 **O(log(m+n))**。

- `0 ≤ m, n ≤ 1000`，`1 ≤ m + n ≤ 2000`
- `[1,3] + [2] → 2.0`；`[1,2] + [3,4] → 2.5`

## 解法探索

### 從合併出發

合併兩個有序陣列 O(m+n)（[[0021]] 的陣列版），取中間即可。甚至不必真的合併，只要雙指標走到第 `(m+n)/2` 個。但這仍是線性時間。對數時間意味著：**每步必須排除一大半候選**。

### 中位數 = 一個「合法的切法」

把合併後的序列從中間切開，左半 `L` 有 `half = (m+n+1)//2` 個元素（總數為奇數時左半多一個）。中位數完全由 `max(L)` 與 `min(R)` 決定。

左半必然由 `nums1` 的前 i 個 + `nums2` 的前 j 個組成，且 `i + j = half`。所以**只要選定 i，j 就確定了**。一個切法 `(i, j)` 是正確的，當且僅當左半每個元素都 ≤ 右半每個元素。由於兩陣列各自有序，只需檢查交叉的兩對：

> [!key]
> `A[i−1] ≤ B[j]` 且 `B[j−1] ≤ A[i]`（A = nums1, B = nums2；越界時視為 −∞ / +∞）

```diagram title="切法示意（i 為 A 左半的元素數）"
A:  A[0] … A[i-1]  |  A[i] … A[m-1]
B:  B[0] … B[j-1]  |  B[j] … B[n-1]
    └──── 左半（共 half 個）──┘  └─── 右半 ───┘
合法 ⇔ A[i-1] ≤ B[j]  且  B[j-1] ≤ A[i]
```

### 單調性：往哪邊調整 i

- 若 `A[i−1] > B[j]`：A 的左半放太多大的元素 → **i 要變小**。
- 若 `B[j−1] > A[i]`：A 的左半放太少（B 的左半太大）→ **i 要變大**。

隨 i 增加，`A[i−1]` 遞增、`B[j]` 遞減（因為 j 減少），所以「`A[i−1] > B[j]`」這個條件對 i 單調：一旦成立就一直成立。這就是二分的依據。

在**較短的陣列**上二分 i ∈ [0, m]，保證 `j = half − i` 落在 [0, n] 內（若在長陣列上二分，j 可能變成負數）。

### 解法一：二分切點（核心解法）

```python solution title="二分切點 O(log min(m,n))"
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        A, B = nums1, nums2
        if len(A) > len(B):
            A, B = B, A                      # 在較短的陣列上二分
        m, n = len(A), len(B)
        half = (m + n + 1) // 2
        lo, hi = 0, m                        # i 的範圍：A 放進左半的元素數
        INF = float("inf")
        while lo <= hi:
            i = (lo + hi) // 2
            j = half - i
            a_left = A[i - 1] if i > 0 else -INF
            a_right = A[i] if i < m else INF
            b_left = B[j - 1] if j > 0 else -INF
            b_right = B[j] if j < n else INF
            if a_left > b_right:
                hi = i - 1                   # A 左半太大，減少 i
            elif b_left > a_right:
                lo = i + 1                   # B 左半太大，增加 i
            else:                            # 合法切法
                if (m + n) % 2:
                    return float(max(a_left, b_left))
                return (max(a_left, b_left) + min(a_right, b_right)) / 2
        raise ValueError("輸入未排序")
```

#### 正確性要點

- 合法切法必然存在（合併後的真實中點就是一個），且二分範圍 [0, m] 包含它，所以迴圈一定在找到後回傳。
- 以 ±∞ 處理邊界，避免四種越界情況的分支爆炸。

#### 複雜度

時間 O(log min(m, n))，空間 O(1)。

### 解法二：第 k 小元素的遞迴折半（補充解法）

更通用的問題：在兩個有序陣列中找第 k 小。比較 `A[k/2−1]` 與 `B[k/2−1]`：較小者及其左側的 k/2 個元素**不可能是第 k 小**（它們前面最多只有 k−2 個元素），可以整批丟棄，k 減半。中位數就是第 ⌈(m+n)/2⌉ 小（偶數時再取下一個）。

```python solution title="第 k 小折半 O(log(m+n))"
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        def kth(a, i, b, j, k):              # a[i:], b[j:] 中第 k 小（k 從 1 起）
            while True:
                if i == len(a):
                    return b[j + k - 1]
                if j == len(b):
                    return a[i + k - 1]
                if k == 1:
                    return min(a[i], b[j])
                step = k // 2
                ni = min(i + step, len(a)) - 1
                nj = min(j + step, len(b)) - 1
                if a[ni] <= b[nj]:
                    k -= ni - i + 1          # 丟棄 a[i..ni]
                    i = ni + 1
                else:
                    k -= nj - j + 1
                    j = nj + 1

        total = len(nums1) + len(nums2)
        if total % 2:
            return float(kth(nums1, 0, nums2, 0, total // 2 + 1))
        return (kth(nums1, 0, nums2, 0, total // 2) + kth(nums1, 0, nums2, 0, total // 2 + 1)) / 2
```

### 過渡解法：雙指標走到中間

```python solution title="合併至中點 O(m+n)"
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        total = len(nums1) + len(nums2)
        i = j = 0
        prev = cur = 0
        for _ in range(total // 2 + 1):
            prev = cur
            if j >= len(nums2) or (i < len(nums1) and nums1[i] <= nums2[j]):
                cur = nums1[i]; i += 1
            else:
                cur = nums2[j]; j += 1
        return float(cur) if total % 2 else (prev + cur) / 2
```

## 解法比較

| 解法 | 時間 | 推廣性 | 備註 |
|---|---|---|---|
| 合併 / 雙指標 | O(m+n) | 低 | 最容易寫對，可作為對拍基準 |
| 第 k 小折半 | O(log(m+n)) | 高：任意第 k 小 | 每步丟棄 k/2 個 |
| 二分切點 | O(log min(m,n)) | 中 | 最優；關鍵是「合法切法」條件 |

## 知識遷移

- **在「切法」上二分**：答案不是某個值或索引，而是一個劃分方式；只要能判斷「切點該往哪邊移」，就能二分。
- **丟棄論證**：第 k 小解法每步丟棄的元素都被證明「排名必然 < k」，與 [[0167]]、[[0011]] 的淘汰論證同一精神。
- **變形**：多個有序陣列的第 k 小 → 用最小堆積（[[0023]] 的思路）；資料流的中位數 → [[0295]] 雙堆積。
- **相關題目**：[[0704]]、[[0033]]、[[0295]]、[[0023]]。

```python test
s = Solution()
assert s.findMedianSortedArrays([1,3], [2]) == 2.0
assert s.findMedianSortedArrays([1,2], [3,4]) == 2.5
assert s.findMedianSortedArrays([], [1]) == 1.0
assert s.findMedianSortedArrays([2], []) == 2.0
assert s.findMedianSortedArrays([0,0], [0,0]) == 0.0
assert s.findMedianSortedArrays([1,2,3,4,5], [6,7,8,9,10]) == 5.5
import random, statistics
random.seed(21)
for _ in range(400):
    a = sorted(random.randint(-20, 20) for _ in range(random.randint(0, 7)))
    b = sorted(random.randint(-20, 20) for _ in range(random.randint(0 if a else 1, 7)))
    assert abs(s.findMedianSortedArrays(a, b) - statistics.median(a + b)) < 1e-9, (a, b)
```
