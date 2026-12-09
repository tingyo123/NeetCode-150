---
summary: 動態消息＝多個「各自按時間排序」的推文串列做 k 路合併取前 10；用全域遞增時間戳排序，最大堆積只存每位使用者目前最新的一則。
tags: [design, heap, k-way merge, hash map]
---

## 題目本質

設計簡化版 Twitter：

- `postTweet(userId, tweetId)`：使用者發推文（tweetId 唯一）。
- `getNewsFeed(userId)`：回傳使用者本人與其追蹤對象的**最新 10 則**推文 ID，由新到舊。
- `follow(followerId, followeeId)` / `unfollow(...)`：追蹤 / 取消追蹤。

限制：使用者 ID ≤ 500，總呼叫數 ≤ 3×10⁴。使用者不會追蹤自己（但 feed 包含自己的推文）。

## 解法探索

### 資料怎麼存

- `follows[u]`：u 追蹤的人（集合，O(1) 加入/刪除，且自動去重）。
- `tweets[u]`：u 的推文串列，按發文順序 append——**本身就依時間排序**。
- 「新舊」需要一個全域時間：每則推文附上遞增的計數器 `time`。（tweetId 不保證依時間遞增，不能用它排序。）

### getNewsFeed 的本質

要從 `{u} ∪ follows[u]` 這些人的推文中，取全域最新的 10 則。每個人的推文串列已經有序——

> [!key]
> 這就是 **k 路合併**（[[0023]]）只取前 10 個：最大堆積中放每個人**最新**的一則推文；彈出一則後，把同一個人的下一則（更舊的）放進去。重複 10 次。

只需處理最多 10 + k 則推文，不需要把所有人的所有推文都拿出來排序。

### 解法一：雜湊表 + k 路合併堆積（核心解法）

```python solution title="雜湊表 + 堆積"
class Twitter:
    def __init__(self):
        self.time = 0
        self.tweets = defaultdict(list)           # user -> [(time, tweetId)]，時間遞增
        self.follows = defaultdict(set)

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.tweets[userId].append((self.time, tweetId))
        self.time += 1

    def getNewsFeed(self, userId: int) -> List[int]:
        heap = []
        for u in self.follows[userId] | {userId}:
            if self.tweets[u]:
                i = len(self.tweets[u]) - 1        # 每人最新一則
                t, tid = self.tweets[u][i]
                heap.append((-t, tid, u, i))       # 負時間：最大堆積
        heapq.heapify(heap)
        feed = []
        while heap and len(feed) < 10:
            _, tid, u, i = heapq.heappop(heap)
            feed.append(tid)
            if i > 0:                              # 同一人的下一則（較舊）
                t, nid = self.tweets[u][i - 1]
                heapq.heappush(heap, (-t, nid, u, i - 1))
        return feed

    def follow(self, followerId: int, followeeId: int) -> None:
        if followerId != followeeId:
            self.follows[followerId].add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.follows[followerId].discard(followeeId)   # discard：不存在也不報錯
```

**細節**
- `unfollow` 用 `discard` 而非 `remove`，取消一個不存在的追蹤不應拋出例外。
- 時間戳唯一，堆積比較時不會進行到後面的欄位比較，但放入 `tid, u, i` 是為了攜帶資訊。

#### 複雜度

設 F = 追蹤人數。`getNewsFeed`：建堆 O(F)、10 次彈出/推入 O(10 log F) → O(F)。其他操作 O(1)。空間 O(使用者數 + 推文數 + 追蹤關係數)。

### 過渡解法：收集全部再排序

把所有相關推文收集後依時間排序取前 10：O(T log T)，T 為相關推文總數。資料量大時遠慢於 k 路合併；可以只取每人最後 10 則再排序，降為 O(10F log(10F))——這個優化本身也說明了「每人最多貢獻 10 則」的觀察。

## 知識遷移

- **系統設計中的 Feed**：「拉模式」（讀取時合併，本題）vs.「推模式」（發文時寫入每位追蹤者的收件匣）。拉模式寫入快、讀取慢；推模式相反。真實系統依使用者的追蹤者數量混合使用。
- **k 路合併取前 m 個**：[[0023]]、有序矩陣中第 k 小（LeetCode 378）。
- **設計題的組合**：[[0146]]（雜湊表 + 雙向串列）、[[0981]]（雜湊表 + 有序串列 + 二分）。

```python test
tw = Twitter()
tw.postTweet(1, 5)
assert tw.getNewsFeed(1) == [5]
tw.follow(1, 2)
tw.postTweet(2, 6)
assert tw.getNewsFeed(1) == [6, 5]
tw.unfollow(1, 2)
assert tw.getNewsFeed(1) == [5]
tw.unfollow(1, 3)
tw2 = Twitter()
for i in range(15):
    tw2.postTweet(1 + i % 3, 100 + i)
tw2.follow(1, 2); tw2.follow(1, 3); tw2.follow(1, 2)
assert tw2.getNewsFeed(1) == [114 - i for i in range(10)]
assert tw2.getNewsFeed(2) == [113, 110, 107, 104, 101]
tw3 = Twitter(); tw3.follow(1, 1); tw3.postTweet(1, 7)
assert tw3.getNewsFeed(1) == [7]
```
