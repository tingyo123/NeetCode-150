---
summary: 逆序儲存讓串列頭就是個位數，正好符合直式加法由低位往高位、帶進位的順序；迴圈持續到兩串列都走完且進位為 0。
tags: [linked list, simulation, carry, dummy node]
---

## 題目本質

兩個非負整數以**逆序**的鏈結串列表示（每個節點一位數），回傳其和，同樣以逆序串列表示。

- 每個串列 `1 ≤ len ≤ 100`，除了數字 0 本身外沒有前導零
- `2→4→3`（342）+ `5→6→4`（465）→ `7→0→8`（807）
- `9→9→9→9→9→9→9` + `9→9→9→9` → `8→9→9→9→0→0→0→1`

## 解法探索

### 為什麼逆序很友善

直式加法從個位開始、逐位相加並把進位帶到下一位。逆序串列的頭節點就是個位數，**走訪順序正好等於加法順序**——不需要反轉、不需要堆疊。

### 不能轉成整數嗎？

在 Python 中整數沒有上限，`int("".join(...))` 確實可行；但在大多數語言中 100 位數會溢位。題目的用意是**模擬逐位加法**，這也是大數運算的基礎。

### 逐位模擬的三個細節

1. 兩串列長度不同：較短者走完後視為 0。
2. 每一位：`total = d1 + d2 + carry`，該位為 `total % 10`，新進位為 `total // 10`。
3. **最後的進位**：如 `5 + 5 = 10`，兩串列都走完後還有 carry = 1，必須再建一個節點。

把三者合併成單一迴圈條件：`while l1 or l2 or carry`。

### 解法一：逐位模擬 + dummy（核心解法）

```python solution title="逐位加法 O(max(m,n))"
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        carry = 0
        while l1 or l2 or carry:
            total = carry
            if l1:
                total += l1.val
                l1 = l1.next
            if l2:
                total += l2.val
                l2 = l2.next
            carry, digit = divmod(total, 10)
            tail.next = ListNode(digit)
            tail = tail.next
        return dummy.next
```

**不變量**：處理完前 k 位後，結果串列正確表示兩數前 k 位之和的低 k 位，`carry` 是第 k 位往上的進位（0 或 1，因為 `9 + 9 + 1 = 19`）。

時間 O(max(m, n))，空間 O(max(m, n))（輸出串列；額外空間 O(1)）。

### 補充：遞迴寫法

`add(l1, l2, carry)` 回傳「從這一位開始的和串列」：建立本位節點，`node.next = add(l1.next, l2.next, new_carry)`。結構與迭代完全對應，用遞迴深度 O(max(m,n)) 換取較短的程式碼。

```python solution title="遞迴逐位相加"
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        def add(a, b, carry):
            if not a and not b and not carry:     # 兩串列都走完且沒有進位：結束
                return None
            total = carry + (a.val if a else 0) + (b.val if b else 0)
            node = ListNode(total % 10)
            node.next = add(a.next if a else None, b.next if b else None, total // 10)
            return node

        return add(l1, l2, 0)
```

## 知識遷移

- **正序儲存**（LeetCode 445）：最高位在頭。方法一：先反轉兩串列（[[0206]]）再套本題；方法二：用兩個堆疊把數字倒出來，從低位加起，並把新節點**插在結果頭部**。
- **大數運算家族**：字串相加（LeetCode 415）、[[0043]]（字串相乘，逐位相乘累加到對應位置）、[[0066]]（加一，進位的特例）。
- **dummy + tail 建構新串列**：[[0021]]、[[0023]]。
- **[[0371]]**：不用 `+` 做加法——把「本位和」與「進位」用 XOR 與 AND 分離，是本題在位元層級的版本。

```python test
s = Solution()
assert list_to_arr(s.addTwoNumbers(build_list([2,4,3]), build_list([5,6,4]))) == [7,0,8]
assert list_to_arr(s.addTwoNumbers(build_list([0]), build_list([0]))) == [0]
assert list_to_arr(s.addTwoNumbers(build_list([9,9,9,9,9,9,9]), build_list([9,9,9,9]))) == [8,9,9,9,0,0,0,1]
assert list_to_arr(s.addTwoNumbers(build_list([5]), build_list([5]))) == [0,1]
import random
random.seed(1)
to_int = lambda a: int("".join(map(str, reversed(a))))
for _ in range(200):
    a = [random.randint(0, 9) for _ in range(random.randint(1, 15))]
    b = [random.randint(0, 9) for _ in range(random.randint(1, 15))]
    if a[-1] == 0 and len(a) > 1: a[-1] = 1
    if b[-1] == 0 and len(b) > 1: b[-1] = 1
    got = list_to_arr(s.addTwoNumbers(build_list(a), build_list(b)))
    assert to_int(got) == to_int(a) + to_int(b)
```
