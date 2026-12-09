---
summary: L0→Ln→L1→Ln−1… 就是「前半」與「反轉後的後半」交錯合併；拆成找中點、反轉、合併三個熟悉的子操作。
tags: [linked list, fast slow pointers, reverse, merge]
---

## 題目本質

把串列 `L0 → L1 → … → Ln−1 → Ln` **原地**重排為 `L0 → Ln → L1 → Ln−1 → L2 → Ln−2 → …`。只能改指標，不能改節點值。

- `1 ≤ n ≤ 5×10⁴`
- `1→2→3→4 → 1→4→2→3`；`1→2→3→4→5 → 1→5→2→4→3`

## 解法探索

### 困難在於「從尾端往前取」

新順序交替地從頭部往後、從尾部往前取節點。單向串列無法從尾端往前走。兩種應對：

1. **把節點存進陣列**，用雙指標從兩端取 → O(n) 空間。
2. **讓後半變成可以從前往後走**：把後半段反轉！

> [!key]
> 目標序列 = 前半 `L0, L1, L2, …` 與「反轉後的後半」`Ln, Ln−1, …` 交錯合併。

於是問題拆成三個已經熟悉的子操作：
1. 快慢指標找中點（[[0141]] 的技巧）並切斷；
2. 反轉後半（[[0206]]）；
3. 交錯合併兩串列（[[0021]] 的走訪方式）。

### 解法一：找中點 + 反轉 + 交錯合併（核心解法）

#### 中點的選法

讓前半長度 ≥ 後半：`slow` 從 head、`fast` 從 head 出發，`while fast.next and fast.next.next` 時各走 1、2 步。結束時 slow 是前半的最後一個節點，`slow.next` 開始為後半。

- n = 4（1,2,3,4）：slow 停在 2 → 前半 `1,2`、後半 `3,4`。
- n = 5（1..5）：slow 停在 3 → 前半 `1,2,3`、後半 `4,5`。

```python solution title="三步驟 O(n) / O(1)"
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        # 1. 找中點：slow 停在前半的最後一個節點
        slow = fast = head
        while fast.next and fast.next.next:
            slow = slow.next
            fast = fast.next.next
        second = slow.next
        slow.next = None                    # 切斷，前半以 None 結尾

        # 2. 反轉後半
        prev = None
        while second:
            nxt = second.next
            second.next = prev
            prev, second = second, nxt
        second = prev

        # 3. 交錯合併：first 與 second 輪流
        first = head
        while second:                       # 後半長度 <= 前半
            n1, n2 = first.next, second.next
            first.next = second
            second.next = n1
            first, second = n1, n2
```

**正確性檢查**：前半長度 = ⌈n/2⌉、後半 = ⌊n/2⌋。合併時每輪消耗兩個節點；後半用完時，前半最多剩一個節點（它的 next 已是 None），結構正確結束。

**常見錯誤**：忘記 `slow.next = None`，會導致合併後形成環。

#### Dry Run（1→2→3→4→5）

| 步驟 | 狀態 |
|---|---|
| 找中點並切斷 | 前半 1→2→3，後半 4→5 |
| 反轉後半 | 5→4 |
| 合併 | 1→5→2→4→3 |

#### 複雜度

時間 O(n)（三次線性走訪），空間 O(1)。

### 解法二：陣列 + 雙指標（補充解法）

```python solution title="存入陣列 O(n) / O(n)"
class Solution:
    def reorderList(self, head: Optional[ListNode]) -> None:
        nodes = []
        cur = head
        while cur:
            nodes.append(cur)
            cur = cur.next
        i, j = 0, len(nodes) - 1
        while i < j:
            nodes[i].next = nodes[j]
            i += 1
            if i == j:
                break
            nodes[j].next = nodes[i]
            j -= 1
        nodes[i].next = None                # 新的尾節點
```

用空間換取隨機存取，思路最直接；但面試通常要求 O(1) 空間，且解法一展示了更多可遷移的技巧。

## 解法比較

| 解法 | 時間 | 空間 | 重點 |
|---|---|---|---|
| 陣列 + 雙指標 | O(n) | O(n) | 隨機存取解決「從尾端往前」 |
| 中點 + 反轉 + 合併 | O(n) | O(1) | 用反轉把「往前」變成「往後」 |

## 知識遷移

**組合式思維**：複雜的鏈結串列操作常可拆成「找中點、反轉、合併、切斷」這幾個基本零件。

- 回文鏈結串列（LeetCode 234）：找中點 + 反轉後半 + 逐一比較。
- 鏈結串列排序（LeetCode 148）：找中點 + 遞迴 + [[0021]] 合併。
- [[0025]]：反轉的局部版本，加上組間接合。
- [[0141]]：快慢指標的原始應用。

```python test
s = Solution()
for n in range(1, 12):
    h = build_list(list(range(1, n + 1)))
    s.reorderList(h)
    arr = list(range(1, n + 1)); exp = []
    i, j = 0, n - 1
    while i <= j:
        exp.append(arr[i])
        if i != j: exp.append(arr[j])
        i += 1; j -= 1
    assert list_to_arr(h) == exp, (n, list_to_arr(h))
h = build_list([1,2,3,4]); s.reorderList(h); assert list_to_arr(h) == [1,4,2,3]
h = build_list([1,2,3,4,5]); s.reorderList(h); assert list_to_arr(h) == [1,5,2,4,3]
```
