---
summary: 反覆取「各位數字平方和」形成一條序列；值很快會落入有限範圍，所以序列必然進入循環——要嘛停在 1，要嘛陷入不含 1 的環。用集合或 Floyd 快慢指標判環。
tags: [math, cycle detection, Floyd, hash set]
---

## 題目本質

「快樂數」：從正整數 n 開始，反覆把它替換成**各位數字的平方和**，若最終得到 1 則為快樂數；若陷入不含 1 的無限循環則不是。

- `1 ≤ n ≤ 2³¹ − 1`
- `19 → True`（1²+9²=82 → 68 → 100 → 1）；`2 → False`

## 解法探索

### 序列會不會無限增長？

若序列可能無限增長，就無法判斷何時該停。估計一下：

> [!key]
> 一個 d 位數的數位平方和最多是 `81·d`。對於 d ≥ 4（n ≥ 1000），`81·d` 遠小於 n 本身：4 位數最多得到 324，10 位數最多 810。所以序列很快會掉到 **≤ 999** 的範圍，之後也一直在 `[1, 243]` 附近（3 位數最多 3·81 = 243）。
> 值只有有限多種 ⇒ 序列必然**重複**，也就是進入循環。

所以只有兩種結局：走到 1（1 的平方和是 1，自成一個環），或進入一個不含 1 的環。（事實上非快樂數都會進入同一個環：4 → 16 → 37 → 58 → 89 → 145 → 42 → 20 → 4。）

問題化為**判斷序列中的環是否包含 1**——[[0141]] 的判環問題。

### 解法一：雜湊集合記錄見過的值（核心解法）

```python solution title="集合判環"
class Solution:
    def isHappy(self, n: int) -> bool:
        def nxt(x):
            s = 0
            while x:
                x, d = divmod(x, 10)
                s += d * d
            return s

        seen = set()
        while n != 1 and n not in seen:
            seen.add(n)
            n = nxt(n)
        return n == 1
```

由於值很快落入 ≤ 243 的範圍，集合大小是常數級。時間 O(log n)（第一步處理 log₁₀ n 位數，之後都是常數），空間 O(1)（實際上有界）。

### 解法二：Floyd 快慢指標（核心解法）

把 `nxt` 看成函式圖上的 next 指標（[[0287]] 的「函式圖」觀點），用 [[0141]] 的快慢指標：快的每次走兩步、慢的走一步，必然在環中相遇。相遇點若為 1 則是快樂數（1 的環長為 1）。

```python solution title="Floyd 判環 O(1) 空間"
class Solution:
    def isHappy(self, n: int) -> bool:
        def nxt(x):
            s = 0
            while x:
                x, d = divmod(x, 10)
                s += d * d
            return s

        slow, fast = n, nxt(n)
        while fast != 1 and slow != fast:
            slow = nxt(slow)
            fast = nxt(nxt(fast))
        return fast == 1
```

空間嚴格 O(1)。

### 補充：已知的循環

因為所有非快樂數都會進入包含 4 的那個環，可以直接寫 `while n != 1 and n != 4`。這依賴一個需要額外證明（或窮舉驗證）的數學事實，面試中說明即可，不建議當作主要解法。

```python solution title="利用已知的環 {4, 16, 37, …}"
class Solution:
    def isHappy(self, n: int) -> bool:
        while n != 1 and n != 4:              # 非快樂數必定落入包含 4 的環
            n = sum(int(d) ** 2 for d in str(n))
        return n == 1
```

## 知識遷移

- **有界的迭代必定循環**：任何把有限集合映射到自身的函式，反覆套用必進入環——[[0287]]、[[0141]]、偽隨機數產生器的週期。
- **判環的兩種工具**：雜湊集合（簡單、O(環長) 空間）、Floyd（O(1) 空間，還能求出環的入口）。
- **數位操作**：`divmod(x, 10)` 逐位取數；[[0007]]、[[0066]]。

```python test
s = Solution()
assert s.isHappy(19) is True
assert s.isHappy(2) is False
assert s.isHappy(1) is True
assert s.isHappy(7) is True
assert s.isHappy(4) is False
happy_under_50 = [1, 7, 10, 13, 19, 23, 28, 31, 32, 44, 49]
assert [x for x in range(1, 50) if s.isHappy(x)] == happy_under_50
assert s.isHappy(2147483647) is False
```
