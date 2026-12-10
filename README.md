# NeetCode 150 演算法知識庫

以「從題目性質推導解法」為主軸的 NeetCode 150 筆記：Python 3、繁體中文，每題一個可離線閱讀的獨立 HTML。

- **閱讀入口**：`site/index.html`
- 共 150 題、18 個分類，題目與順序依 <https://neetcode.io/practice/practice/neetcode150> 核對（2026-12-09，官方網站即時版本）
- 350 份完整解法程式碼，全部通過本地測資（`progress.json` 有逐題紀錄）
- 每個核心解法與補充解法（150 題共 333 個，只有「過渡解法」不附）都有**互動 Dry Run**：以實際執行 Python 追蹤出的每一步，可逐步前進、後退、自動播放，並標出決策、不變量、剪枝與易錯點，還有讓讀者先預測下一步的練習

## 目錄結構

```text
NeetCode-150/
├── site/                       ← 生成的網站（直接閱讀或部署這個資料夾）
│   ├── index.html              分類索引（含關鍵洞察摘要與搜尋）
│   └── 01-Arrays-and-Hashing/
│       └── 0001-two-sum.html   每題一個 standalone HTML
├── content/                    原始內容（Markdown + 隱藏的測試區塊）
├── dryrun/                     互動 Dry Run 規格（輸入、註解規則、預測題、關鍵洞察；格式見 dryrun/README.md）
├── template/                   共用 HTML 模板、CSS、JS（dryrun.js / dryrun.css 為 Dry Run 播放器）
├── tools/
│   ├── build.py                content → site（含內容檢查）
│   ├── verify.py               執行每題每個解法的測資
│   ├── check_layout.py         連結、離線資源與跨尺寸排版檢查（Playwright）
│   ├── dryrun.py               Dry Run：實際執行追蹤、頁面元件生成、一致性檢查
│   ├── dryrun_runner.py        Dry Run 追蹤子行程（sys.settrace）
│   ├── check_dryrun.py         Dry Run 逐步瀏覽器檢查（Playwright）
│   ├── lc_prelude.py           模擬 LeetCode 環境（ListNode、TreeNode 等）
│   └── common.py
├── problems.json               官方題目清單（分類、順序、難度、連結）
└── progress.json               每題的內容／測試／建置／排版狀態
```

命名規則：分類資料夾為 `分類順序-英文分類名稱`，題目檔案為 `四位數題號-英文slug.html`。所有跨題連結與返回索引都使用相對路徑。

## 每題頁面包含什麼

題目本質 → 解法探索（思路推導、核心原理、程式實作、複雜度）→ 互動 Dry Run → 解法比較 → 知識遷移（辨識線索、失效條件、變形、相關題目）。頁首有題號、難度、分類、LeetCode 原題連結，以及一句「關鍵洞察」方便複習。

### 互動 Dry Run

每個核心解法與補充解法之後都有一個（一題有多個時各自一個，標題為「互動 Dry Run：解法名稱」；只有標為「過渡解法」的暴力／過渡寫法不附），用一組有代表性的小輸入走完整個執行過程。頁面不再使用手寫的靜態逐步表格，執行過程一律由互動 Dry Run 呈現：

- **逐步執行**：上一步／下一步、進度條、自動播放（0.5×–4×），鍵盤 ← → 與空白鍵；程式碼中藍色是剛執行完的行、橘色箭頭是下一行。
- **狀態一致**：每一步的變數、陣列、雜湊表、集合、堆積、鏈結串列、二元樹、Trie 與呼叫堆疊，都是建置時以 `sys.settrace` 實際執行 Python 解法記錄下來的；這一步改變的變數與元素會被標黃，並列出「變更」摘要。
- **教學標記**：決策、不變量、剪枝、易錯、關鍵等步驟有醒目的說明，可用「關鍵步」按鈕直接跳轉。
- **先預測**：開啟「預測模式」時，前進到預測步驟前會先請讀者作答，作答後揭曉並解釋。
- **總結**：元件底部是本題的關鍵洞察（JavaScript 停用時也會顯示，並列出所有關鍵步驟的文字版）。

標示「✓ 已測試」的程式碼可以直接提交到 LeetCode。7 題 LeetCode 付費題（271、286、252、253、261、323、269）已在頁面標示，NeetCode 網站可免費練習；其中 271 與 252/253 的類別名稱或輸入型別在兩個網站上略有不同，頁面內有說明。

## 離線閱讀

所有 CSS、JavaScript、語法高亮都已內嵌在每個 HTML 中（高亮在建置時完成，不依賴 JavaScript），不使用 CDN、外部字型、伺服器或網路。

### Windows（Chrome、Edge）

1. 解壓縮 `NeetCode-150.zip`。
2. 雙擊 `site/index.html`，或把它拖進瀏覽器。
3. 所有功能都可使用：章節導覽、題目間切換、索引搜尋、程式碼複製。

（Chromium 把 `file://` 視為安全來源，剪貼簿 API 可用；若被企業原則封鎖，按鈕會改用備援方式，最後會選取程式碼讓你手動複製。）

### iPhone

iOS 沒有讓 Safari 直接瀏覽本機資料夾的方法，因此本機檔案預覽與網站瀏覽的能力不同：

| 方式 | 排版與語法高亮 | 章節目錄 | 題目間連結 | 複製按鈕 | 搜尋 |
|---|---|---|---|---|---|
| **Safari 瀏覽已部署的網站**（建議） | ✓ | ✓ | ✓ | ✓ | ✓ |
| 「檔案」App 點開 HTML（Quick Look 預覽） | ✓ | 可展開；頁內跳轉視系統版本而定 | 通常無法跳到其他檔案 | 通常不顯示（JavaScript 受限），可長按選取程式碼手動複製 | ✗ |
| 支援本機 HTML 的第三方檔案／閱讀 App | ✓ | 視 App 而定 | 視 App 而定 | 視 App 而定 | 視 App 而定 |

要點：

- **響應式排版相容不等於本機互動功能完全相容。** 頁面在窄螢幕上的版面、字級、表格與程式碼的局部水平捲動，在任何能渲染 HTML 的檢視器中都相同；但目錄跳轉、跨檔連結、複製按鈕、搜尋依賴檢視器是否允許 JavaScript 與本機檔案間的導覽。
- 頁面採漸進式增強：即使 JavaScript 完全停用，內容、樣式、語法高亮、目錄（`<details>` 展開）都完整，程式碼可以手動選取複製。
- 在 iPhone 上獲得完整體驗最簡單的方法，是把 `site/` 部署成靜態網站（見下節），再用 Safari 開啟；可加入主畫面當作 App 使用。

## 靜態網站部署

`site/` 是純靜態檔案，不需要任何建置步驟，任何靜態主機都可以：

- **GitHub Pages**：把 `site/` 的內容推到儲存庫（或 `docs/` 資料夾），在 Settings → Pages 啟用。
- **Cloudflare Pages / Netlify**：建立專案時直接上傳 `site/` 資料夾（Netlify 支援拖放部署），不需要設定建置指令。
- **本機區網**：在 `site/` 中執行 `python -m http.server 8000`，同一 Wi-Fi 下的 iPhone 以 `http://電腦IP:8000` 開啟（注意：非 HTTPS 時 Safari 的剪貼簿 API 不可用，複製按鈕會退回備援方式或選取程式碼）。

如果要放在子路徑（例如 `https://user.github.io/neetcode/`），不需要任何修改——所有連結都是相對路徑。

## 維護方式

需求：Python 3.10+，`pip install markdown pygments`（版型檢查另需 `pip install playwright` 與瀏覽器）。

```bash
python3 tools/verify.py            # 執行所有測資（--pending 只跑未通過的；或指定題號）
python3 tools/dryrun.py            # Dry Run 一致性檢查：追蹤可重現、追蹤結果 = 直接執行的結果
python3 tools/dryrun.py --todo     # 列出還缺 Dry Run 的解法（核心＋補充；過渡解法除外）
python3 tools/build.py             # 重建所有頁面與索引（會檢查必要章節、測試區塊、交叉連結，並嵌入 Dry Run）
python3 tools/check_dryrun.py      # Dry Run 逐步瀏覽器檢查（每一步的標亮行、溢出、預測流程、自動播放）
python3 tools/check_layout.py      # 相對連結 / 錨點 / 外部資源 + 手機與桌機尺寸排版檢查
python3 tools/check_layout.py --engines chromium,webkit --shots shots/   # 加上 WebKit 與截圖
```

### 內容格式（`content/*.md`）

- 開頭 front matter：`summary`（關鍵洞察，顯示在頁首與索引）與 `tags`。
- 章節：`## 題目本質`、`## 解法探索`（每個解法一個 `###`）、`## 解法比較`（按需）、`## 知識遷移`。
- 程式碼區塊的資訊字串：
  - `` ```python solution title="..." `` —— 完整可提交的解法，會被測試並標示「✓ 已測試」；
  - `` ```python title="..." `` —— 只顯示、不測試（模板、片段、對照用程式碼）；
  - `` ```python test `` —— 測資，不會顯示在頁面上，會對每個 solution 分別執行；
  - `` ```python setup `` —— 測試前執行的輔助定義（例如題目專用的 Node 類別），不會顯示；
  - `` ```diagram `` / `` ```text `` —— 等寬圖解。
- 交叉連結：`[[0001]]` 會被轉成相對連結「1. Two Sum」；`[[0001|自訂文字]]` 可自訂文字。
- 提示框：引用區塊開頭寫 `[!key]`、`[!tip]`、`[!warn]` 或 `[!note]`。

修改內容後依序執行 `verify.py` → `dryrun.py` → `build.py` → `check_layout.py`（Dry Run 有變動時再加上 `check_dryrun.py`）。`progress.json` 由這些腳本自動更新：`content`、`tests`、`built`、`layout` 四個欄位都通過的題目即為完成；若要中斷後續作，用 `verify.py --pending` 只處理尚未通過的題目。

## 驗證範圍與已知限制

- **程式正確性**：每題每個標示為 solution 的程式碼都在本地以 LeetCode 相同的隱式匯入環境執行測資；多數題目另有隨機對拍（與暴力解比較）。這不等於在 LeetCode 線上評測（含效能上限）實際提交過。
- **Dry Run 一致性**：狀態由實際執行產生；`dryrun.py` 另外確認兩次追蹤完全相同、追蹤結果與不追蹤直接執行的結果相同。以 `PYTHONHASHSEED=0` 執行，因此迭代字串集合的順序在你的電腦上可能不同（只影響少數題目的探索順序，不影響答案）。
- **排版**：在 Chromium 上以 320、375、390、430（行動裝置模擬：觸控、3x 像素比）與 1280、1440、1920 CSS px 檢查全部 151 頁，確認沒有整頁水平溢出、元素未超出視窗、沒有主控台錯誤或外部請求、JavaScript 停用時內容完整、複製按鈕能正確寫入剪貼簿。
- **WebKit / iOS Safari 未實際測試**：建置環境無法下載 Playwright 的 WebKit 引擎，也沒有實體 iPhone 可用。樣式刻意避開 Safari 不支援的功能（`color-mix` 有備援、`backdrop-filter` 帶 `-webkit-` 前綴、使用 safe-area inset、表單字級 16px 避免自動縮放），但仍建議在 iPhone 上實際開啟確認。
- iPhone「檔案」App 的 Quick Look 預覽對 JavaScript 與跨檔連結的支援依 iOS 版本而異（見上方表格），以 Safari 瀏覽部署後的網站為準。
