# OEIS 編輯草稿：A265382（更正遞迴，並補證明）

由使用者本人登入 OEIS 後送出。Claude 只準備內容清單，不代為送出。

送出前：
- **先讀** OEIS 對 AI 輔助內容的規定（docs/RESEARCH_STANDARDS.md 第 7 節）：下面英文只是參考，**留言用自己的話重寫**。
- 下面英文**不要直接貼**，用自己的話寫。送出前上 OEIS 網站看一眼條目現況。
- **一次只送一條。** 這條和 A269637、A283644 分開送，等編輯處理完一條再送下一條。
- **署名：** `- _Chi Hsia_, Dec 03 2026`（改成實際送出那天）。
- **自己驗一次（只要計算機）：** 條目資料前幾項 1, 4, 8, 13, 20, 27。原遞迴 n = 5：2·20 − 2·13 − 8 + 4 = 10，但 a(5) = 27，不對。新遞迴 n = 5 要用 a(4), a(3), a(2), a(1), a(0) = 20, 13, 8, 4, 1：20 + 2·13 − 2·8 − 4 + 1 = 27，對。n = 6：27 + 2·20 − 2·13 − 8 + 4 = 37，對。
- 要能用自己的話說出大意：「從第 1 列起，奇數列是 111 後面接 0011 重複、偶數列是 111 後面接 0111 重複再接 01；用規則表檢查一次就知道它一直這樣下去。數 1 的個數再加起來就是 Barker 的公式。」

## FORMULA

把 Barker 那段裡的這一行

```
a(n) = 2*a(n-1) - 2*a(n-2) - a(n-3) + a(n-4) for n>4.
```

請編輯改成

```
a(n) = a(n-1) + 2*a(n-2) - 2*a(n-3) - a(n-4) + a(n-5) for n>4.
```

（這是同段 g.f. 分母 (1-x)^3*(1+x)^2 = 1 - x - 2x^2 + 2x^3 + x^4 - x^5 給的遞迴；原式在 n = 5 就不符合資料。）

另外加一行（可選，證明）：

```
The conjectures above are true: for n >= 1, row 2m+1 of the automaton is 111(0011)^m and row 2m (m >= 1) is 111(0111)^(m-1)01 (induction: apply the rule to each block of four cells), so row n has n+2 ON cells for odd n and 3n/2+1 for even n >= 2; summing gives the formula for a(n). - _Chi Hsia_, Dec 03 2026
```

**LINKS**（可選，等 GitHub 合併後才有效）：

```
Chi Hsia, <a href="https://github.com/Bonnie9981/Project-Discovery/blob/main/paper/a265382-rule158.md">Rule 158 from a single ON cell: row shapes and the total number of ON cells</a>, 2026. Written with the help of an LLM (Claude).
```

**Reason for edit**：`Corrected the recurrence (the old one fails at n=5) and added a proof of the conjectures.`
