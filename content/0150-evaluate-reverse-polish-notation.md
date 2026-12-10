---
summary: 後綴表示式中，運算子總是作用在「最近產生的兩個值」上；運算元入堆，遇運算子彈出兩個、計算、結果再入堆。注意彈出順序與向零截斷的除法。
tags: [stack, expression evaluation]
---

## 題目本質

計算逆波蘭表示式（後綴表示式）`tokens` 的值。運算子為 `+ - * /`，除法**向零截斷**。保證輸入有效、不會除以零、中間結果在 32 位元範圍內。

- `["2","1","+","3","*"] → 9`（即 `(2+1)*3`）
- `["4","13","5","/","+"] → 6`（`4 + 13/5 = 4 + 2`）
- `["10","6","9","3","+","-11","*","/","*","17","+","5","+"] → 22`

## 解法探索

### 為什麼後綴不需要括號

中綴 `(2+1)*3` 需要括號表達優先順序；後綴 `2 1 + 3 *` 中，運算子出現時，它的兩個運算元一定是**緊接在它之前、最近算出的兩個值**。這種「最近的先被使用」就是堆疊。

> [!key]
> 掃描 tokens：數字入堆；運算子彈出兩個值 `b`（先彈出，右運算元）與 `a`（後彈出，左運算元），計算 `a op b` 後把結果入堆。最後堆中唯一的值即答案。

### 兩個陷阱

1. **運算元順序**：`["4","2","-"]` 是 `4 − 2 = 2`。先彈出的是 `2`（右運算元）。對 `-` 與 `/` 順序錯誤就會出錯。
2. **除法截斷方向**：題目要求向零截斷，`-7 / 2 = -3`。Python 的 `//` 是**向下取整**，`-7 // 2 = -4`，錯誤。正確寫法：`int(a / b)`（浮點除法後向零截斷；在 32 位元範圍內精度足夠）或用符號判斷做整數除法。

### 解法一：堆疊（核心解法）

```python solution title="堆疊 O(n)"
class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        stack = []
        for t in tokens:
            if t in ("+", "-", "*", "/"):
                b = stack.pop()                    # 右運算元先彈出
                a = stack.pop()
                if t == "+":
                    stack.append(a + b)
                elif t == "-":
                    stack.append(a - b)
                elif t == "*":
                    stack.append(a * b)
                else:
                    q = abs(a) // abs(b)           # 向零截斷的整數除法
                    stack.append(q if (a < 0) == (b < 0) else -q)
            else:
                stack.append(int(t))               # 可處理 "-11" 這類負數
        return stack[0]
```

**判斷運算子而非判斷數字**：`"-11"` 以 `-` 開頭但是數字，用 `t.isdigit()` 判斷會誤判。用「是否屬於四個運算子」判斷最安全。

#### 複雜度

時間 O(n)，空間 O(n)。

### 補充：遞迴（從尾端解析）

最後一個 token 一定是運算子（或唯一的數字）；它的右運算元是「緊接在前的完整子表示式」，左運算元是再前面的子表示式。從尾端遞迴解析即可，等於把堆疊交給呼叫堆疊。結構上更接近「表示式樹」：後綴表示式就是表示式樹的後序走訪。

```python solution title="從尾端遞迴解析"
class Solution:
    def evalRPN(self, tokens: List[str]) -> int:
        pos = len(tokens)

        def parse():                          # 解析「結尾在 pos − 1 的完整子表示式」並求值
            nonlocal pos
            pos -= 1
            tok = tokens[pos]
            if tok not in {"+", "-", "*", "/"}:
                return int(tok)
            right = parse()                   # 緊接在前的子表示式是右運算元
            left = parse()                    # 再往前的是左運算元
            if tok == "+":
                return left + right
            if tok == "-":
                return left - right
            if tok == "*":
                return left * right
            return int(left / right)          # 向零截斷

        return parse()
```

## 知識遷移

- **表示式樹與走訪**：前序 = 波蘭表示式、中序 = 一般寫法（需括號）、後序 = 逆波蘭。理解這點就能把 [[0105]]（由走訪序列重建樹）與本題連起來。
- **中綴轉後綴**（Shunting-yard 演算法）：用一個運算子堆疊處理優先順序與括號；基本計算機（LeetCode 224、227）是它的應用。
- **堆疊處理「延遲的配對」**：[[0020]]（括號配對）、[[0739]]（等待更高的溫度）。
- **向零截斷 vs. 向下取整**：[[0007]]、[[0371]] 中的負數處理也需要留意 Python 的取整語意。

```python test
s = Solution()
assert s.evalRPN(["2","1","+","3","*"]) == 9
assert s.evalRPN(["4","13","5","/","+"]) == 6
assert s.evalRPN(["10","6","9","3","+","-11","*","/","*","17","+","5","+"]) == 22
assert s.evalRPN(["4","2","-"]) == 2
assert s.evalRPN(["-7","2","/"]) == -3
assert s.evalRPN(["7","-2","/"]) == -3
assert s.evalRPN(["-7","-2","/"]) == 3
assert s.evalRPN(["18"]) == 18
```
