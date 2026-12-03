# OEIS 編輯草稿：A283644（Barker 猜想與資料矛盾）

由使用者本人登入 OEIS 後送出。Claude 只準備內容清單，不代為送出。

送出前：
- **先讀** OEIS 對 AI 輔助內容的規定（docs/RESEARCH_STANDARDS.md 第 7 節）：下面英文只是參考，**留言用自己的話重寫**。
- **一次只送一條。** 下面英文**不要直接貼**，用自己的話寫。送出前上 OEIS 網站看一眼條目現況（我們用的離線資料是最近一次同步，條目可能已經有人改過）。
- **署名：** `- _Chi Hsia_, Dec 03 2026`（改成實際送出那天）。
- **自己驗一次（只用條目資料）：** a(3) = 1101、a(4) = 10101、a(11) = 110011001101、a(12) = 1010111011101。Barker 式 n = 12：10·a(11) + a(4) − 10·a(3) = 1100110011010 + 10101 − 11010 = 1100110010101，和 a(12) 不一樣。
- 新公式只是「算到 n = 500 都對」，**要寫 Conjecture／Empirical**，不能說證明了。
- 要能用自己的話說出大意：「把每一步的數字印出來，從大約第 16 步起，第 n 步的數字 = 第 n−8 步的數字後面（右邊、低位）再接 8 位（偶數步接 11011101、奇數步接 11001101）。所以 a(n) 要和 a(n−2)、a(n−8)、a(n−10) 比，係數是 10^8；Barker 的式子是每一步接 1 位的形式，對不上。」

## FORMULA

把 Barker 那段（G.f. 和 a(n) = 10*a(n-1) + a(n-8) - 10*a(n-9) for n>11 兩行）請編輯刪掉或標明錯誤，換成：

```
The conjectures from Colin Barker (Mar 14 2017) do not match the data: the recurrence fails for n = 12 (10*a(11) + a(4) - 10*a(3) = 1100110010101 but a(12) = 1010111011101), and the g.f. gives a(2) = 111 instead of 101. - _Chi Hsia_, Dec 03 2026
Conjecture: a(n) = a(n-2) + 10^8*a(n-8) - 10^8*a(n-10) for n > 15 (checked for n <= 500 by simulating the automaton). - _Chi Hsia_, Dec 03 2026
```

（同族 A283645、A283646、A283647 的公式形式是對的，只是「for n>11」應為「for n>15」。這三條要不要一起提，等這條被處理後再說，不要一次送。）

**Reason for edit**：`The conjectured recurrence (n=12..19) and g.f. (from n=2) contradict the data; replaced by a recurrence that fits.`
